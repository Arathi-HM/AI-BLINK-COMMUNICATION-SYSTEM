"""Authentication & Real SMTP OTP Verification Endpoints for EyeSpeak AI."""

from datetime import datetime, timezone
import json
import logging
import re
import secrets
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.email import (
    dispatch_smtp_email,
    send_registration_otp_email,
    send_password_reset_otp_email,
    send_test_email,
    EmailDeliveryError,
)
from app.db.repositories.otp_repo import otp_repo
from app.db.repositories.user_repo import hash_password, verify_password, user_repo
from app.db.session import get_db
from app.models.caregiver import Caregiver
from app.models.patient import Patient
from app.models.user import User
from sqlalchemy import func

logger = logging.getLogger("eyespeak.auth")
router = APIRouter()

EMAIL_REGEX = re.compile(r"^[\w\.-]+@[\w\.-]+\.\w+$")
USERNAME_REGEX = re.compile(r"^[a-zA-Z0-9_\.\-]{3,40}$")


def check_email_uniqueness_across_roles(db: Session, clean_email: str, requested_role: str) -> None:
    """Validate that an email belongs to ONLY ONE account across all clinical roles (PATIENT, CAREGIVER, DOCTOR).

    Checks:
    1. Users table (PATIENT, CAREGIVER, DOCTOR)
    2. Patients table (PATIENT)
    3. Caregivers table (CAREGIVER, DOCTOR)
    4. Active pending registration OTPs in email_otps table
    """
    clean_email = clean_email.strip().lower()
    req_role = requested_role.strip().upper()

    # 1. Central users table
    existing_user = db.query(User).filter(func.lower(User.email) == clean_email).first()
    if existing_user:
        user_role = (existing_user.role or "").strip().upper()
        if user_role != req_role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This email address is already registered with another role. Please use a different email address.",
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="An account with this email address already exists. Please sign in instead.",
            )

    # 2. Patients table
    existing_patient = db.query(Patient).filter(func.lower(Patient.email) == clean_email).first()
    if existing_patient:
        if req_role != "PATIENT":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This email address is already registered with another role. Please use a different email address.",
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="An account with this email address already exists. Please sign in instead.",
            )

    # 3. Caregivers table
    existing_caregiver = db.query(Caregiver).filter(func.lower(Caregiver.email) == clean_email).first()
    if existing_caregiver:
        cg_role_raw = (existing_caregiver.role or "").upper()
        if "DOCTOR" in cg_role_raw or "PHYSICIAN" in cg_role_raw:
            cg_role = "DOCTOR" if "CAREGIVER" not in cg_role_raw else "CAREGIVER"
        else:
            cg_role = "CAREGIVER"

        if cg_role != req_role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This email address is already registered with another role. Please use a different email address.",
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="An account with this email address already exists. Please sign in instead.",
            )

    # 4. Active pending registration OTP in email_otps
    active_otp = otp_repo.get_active_otp(db, clean_email, "REGISTRATION", channel="EMAIL")
    if active_otp and active_otp.payload:
        try:
            pending_data = json.loads(active_otp.payload)
            pending_role = (pending_data.get("role") or "").strip().upper()
            if pending_role and pending_role != req_role:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="This email address is already registered with another role. Please use a different email address.",
                )
        except (json.JSONDecodeError, TypeError):
            pass


def validate_password_complexity(password: str) -> Optional[str]:
    """Validate password against Google-style 5 clinical security criteria:
    1. At least 8 characters
    2. At least 1 uppercase letter (A-Z)
    3. At least 1 lowercase letter (a-z)
    4. At least 1 number (0-9)
    5. At least 1 special character (e.g. ! @ # $ % ^ & *)
    """
    if len(password) < 8:
        return "Password must contain at least 8 characters."
    if not re.search(r"[A-Z]", password):
        return "Password must contain at least 1 uppercase letter (A-Z)."
    if not re.search(r"[a-z]", password):
        return "Password must contain at least 1 lowercase letter (a-z)."
    if not re.search(r"[0-9]", password):
        return "Password must contain at least 1 number (0-9)."
    if not re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>\/?~`]", password):
        return "Password must contain at least 1 special character (! @ # $ % ^ & *)."
    return None


# -----------------------------------------------------------------------------
# PYDANTIC SCHEMAS
# -----------------------------------------------------------------------------

class UserDTO(BaseModel):
    id: int
    name: str
    username: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    role: str
    identifier_code: Optional[str] = None
    is_verified: bool = True
    email_verified: bool = True
    phone_verified: bool = False


class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    username: Optional[str] = Field(default=None, max_length=100)
    email: Optional[str] = Field(default=None, max_length=255)
    phone: Optional[str] = Field(default=None, max_length=50)
    password: str = Field(..., min_length=8)
    confirm_password: str = Field(..., min_length=8)
    role: str = Field(default="PATIENT", description="PATIENT, CAREGIVER, or DOCTOR")
    identifier_code: Optional[str] = None
    channel: str = Field(default="EMAIL", description="EMAIL or SMS")


class VerifyOtpRequest(BaseModel):
    email: Optional[str] = None
    phone: Optional[str] = None
    identifier: Optional[str] = None
    otp_code: Optional[str] = Field(default=None, min_length=4, max_length=10)
    otp: Optional[str] = Field(default=None, min_length=4, max_length=10)
    channel: str = "EMAIL"

    @property
    def effective_identifier(self) -> str:
        val = (self.identifier or self.email or self.phone or "").strip()
        return val

    @property
    def effective_code(self) -> str:
        return (self.otp_code or self.otp or "").strip()


class ResendOtpRequest(BaseModel):
    email: Optional[str] = None
    phone: Optional[str] = None
    identifier: Optional[str] = None
    channel: str = "EMAIL"

    @property
    def effective_identifier(self) -> str:
        return (self.identifier or self.email or self.phone or "").strip()


class LoginRequest(BaseModel):
    email: Optional[str] = None
    username: Optional[str] = None
    phone: Optional[str] = None
    identifier: Optional[str] = None
    password: str = Field(..., min_length=1)
    role: Optional[str] = None

    @property
    def effective_identifier(self) -> str:
        return (self.identifier or self.email or self.username or self.phone or "").strip()


class ForgotPasswordRequest(BaseModel):
    email: Optional[str] = None
    phone: Optional[str] = None
    identifier: Optional[str] = None
    channel: str = "EMAIL"

    @property
    def effective_identifier(self) -> str:
        return (self.identifier or self.email or self.phone or "").strip()


class VerifyResetOtpRequest(BaseModel):
    email: Optional[str] = None
    phone: Optional[str] = None
    identifier: Optional[str] = None
    otp_code: Optional[str] = None
    otp: Optional[str] = None
    channel: str = "EMAIL"

    @property
    def effective_identifier(self) -> str:
        return (self.identifier or self.email or self.phone or "").strip()

    @property
    def effective_code(self) -> str:
        return (self.otp_code or self.otp or "").strip()


class ResetPasswordRequest(BaseModel):
    email: Optional[str] = None
    phone: Optional[str] = None
    identifier: Optional[str] = None
    reset_token: str = Field(..., min_length=10)
    new_password: str = Field(..., min_length=8)
    confirm_password: str = Field(..., min_length=8)

    @property
    def effective_identifier(self) -> str:
        return (self.identifier or self.email or self.phone or "").strip()


class ValidatePasswordRequest(BaseModel):
    password: str = Field(..., min_length=1)


class EmailTestRequest(BaseModel):
    email: str


# -----------------------------------------------------------------------------
# REGISTRATION & OTP ENDPOINTS (REAL SMTP OTP)
# -----------------------------------------------------------------------------

@router.post("/register")
@router.post("/send-email-otp")
def register_and_dispatch_otp(payload: RegisterRequest, db: Session = Depends(get_db)):
    """Validate registration details and dispatch a real 6-digit OTP via Gmail SMTP."""
    # 1. Validate matching passwords
    if payload.password != payload.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match. Please re-enter your password.",
        )

    # 2. Validate password complexity
    complexity_error = validate_password_complexity(payload.password)
    if complexity_error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=complexity_error)

    # 3. Validate Role
    clean_role = payload.role.upper().strip()
    if clean_role not in ("PATIENT", "CAREGIVER", "DOCTOR"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid clinical role selected.")

    # 4. Email validation & duplicate check across all roles
    clean_email = payload.email.strip().lower() if payload.email else None
    if not clean_email or not EMAIL_REGEX.match(clean_email):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Please provide a valid email address.")

    check_email_uniqueness_across_roles(db, clean_email, clean_role)

    # 5. Username uniqueness check
    clean_username = payload.username.strip() if payload.username else None
    if clean_username:
        existing_user = user_repo.get_by_username(db, clean_username)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Username '{clean_username}' is already taken. Please choose another username.",
            )

    # 5b. Phone uniqueness check
    clean_phone = payload.phone.strip() if payload.phone else None
    if clean_phone:
        existing_phone = user_repo.get_by_phone(db, clean_phone)
        if existing_phone:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="An account with this phone number already exists.",
            )

    # 6. Store pending registration in email_otps table
    pending_payload = {
        "name": payload.name.strip(),
        "username": clean_username,
        "email": clean_email,
        "phone": clean_phone,
        "role": clean_role,
        "raw_password": payload.password,
        "identifier_code": payload.identifier_code,
    }

    # Check 30s cooldown if previous registration OTP exists (Rule 3, 5, 11)
    last_reg_otp = otp_repo.get_latest_otp(db, clean_email, "REGISTRATION", channel="EMAIL")
    if last_reg_otp and last_reg_otp.last_sent_at:
        now = datetime.now(timezone.utc)
        last_sent = last_reg_otp.last_sent_at.replace(tzinfo=timezone.utc) if last_reg_otp.last_sent_at.tzinfo is None else last_reg_otp.last_sent_at
        elapsed = (now - last_sent).total_seconds()
        if elapsed < 30:
            remaining = int(30 - elapsed)
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Please wait {remaining} seconds before requesting a new verification code.",
            )

    otp_record = otp_repo.create_otp(
        db=db,
        identifier=clean_email,
        purpose="REGISTRATION",
        channel="EMAIL",
        payload_data=pending_payload,
        expires_in_minutes=settings.OTP_EXPIRE_MINUTES,
    )

    # 7. Dispatch Real 6-Digit OTP via SMTP
    try:
        send_registration_otp_email(
            to_email=clean_email,
            otp_code=otp_record.otp_code,
            user_name=payload.name.strip(),
        )
    except EmailDeliveryError as exc:
        logger.error("[AUTH] Registration SMTP failed for %s: %s", clean_email, exc)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to send verification code. Please check the email service configuration.",
        )

    return {
        "success": True,
        "message": "Verification code sent to your email. Please check your inbox and spam folder.",
        "requires_otp": True,
        "channel": "EMAIL",
        "email": clean_email,
        "expires_in_minutes": settings.OTP_EXPIRE_MINUTES,
        "cooldown_seconds": 30,
    }


@router.post("/verify-registration-otp")
@router.post("/verify-email-otp")
def verify_registration_otp(payload: VerifyOtpRequest, db: Session = Depends(get_db)):
    """Verify the 6-digit SMTP OTP and create the active user account."""
    target_ident = payload.effective_identifier
    code = payload.effective_code

    if not target_ident:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email address is required.")
    if not code or len(code) < 4:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Please enter the 6-digit verification code.")

    clean_email = target_ident.strip().lower()
    active_otp = otp_repo.get_active_otp(db, clean_email, "REGISTRATION", channel="EMAIL")

    if not active_otp:
        # Rule 10: Old OTP after requesting a new one or after prior invalidation
        if otp_repo.is_previous_otp(db, clean_email, "REGISTRATION", code):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This verification code is no longer valid. Please use the latest code.",
            )
        # Check if user had any OTP that expired
        latest_any = otp_repo.get_latest_otp(db, clean_email, "REGISTRATION", channel="EMAIL")
        if latest_any:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Verification code expired. Please request a new code.",
            )
        # Rule 8: Outright invalid
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification code. Please try again.",
        )

    now = datetime.now(timezone.utc)
    expires_at = active_otp.expires_at.replace(tzinfo=timezone.utc) if active_otp.expires_at.tzinfo is None else active_otp.expires_at

    # Rule 9 & 10: Check expiration
    if now > expires_at:
        if active_otp.otp_code == code:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Verification code expired. Please request a new code.",
            )
        if otp_repo.is_previous_otp(db, clean_email, "REGISTRATION", code, latest_id=active_otp.id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This verification code is no longer valid. Please use the latest code.",
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification code. Please try again.",
        )

    if active_otp.attempts >= 5:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Maximum verification attempts exceeded. Please request a new code.",
        )

    # Check code match
    if active_otp.otp_code != code:
        otp_repo.increment_attempts(db, active_otp)
        # Rule 10: Old OTP after requesting a new one
        if otp_repo.is_previous_otp(db, clean_email, "REGISTRATION", code, latest_id=active_otp.id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This verification code is no longer valid. Please use the latest code.",
            )
        # Rule 8: Incorrect OTP
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification code. Please try again.",
        )

    # Rule 7: Correct latest OTP -> Mark OTP consumed & create user
    otp_repo.consume_otp(db, active_otp)

    # Extract pending registration payload
    pending = json.loads(active_otp.payload) if active_otp.payload else {}
    if not pending or not pending.get("email"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Registration session expired. Please register again.",
        )

    pending_email = pending["email"].strip().lower()
    pending_role = (pending.get("role") or "PATIENT").upper().strip()

    # Re-validate email uniqueness before creating account to prevent race conditions
    check_email_uniqueness_across_roles(db, pending_email, pending_role)

    # Create active user account in DB
    hashed = hash_password(pending["raw_password"])
    new_user = user_repo.create_verified_user(
        db=db,
        name=pending.get("name", "EyeSpeak User"),
        email=pending_email,
        hashed_password=hashed,
        role=pending_role,
        username=pending.get("username"),
        phone=pending.get("phone"),
        identifier_code=pending.get("identifier_code"),
        verification_method="EMAIL",
    )

    token = secrets.token_urlsafe(32)

    return {
        "success": True,
        "message": "Email verified successfully.",
        "user": UserDTO(
            id=new_user.id,
            name=new_user.name,
            username=new_user.username,
            email=new_user.email,
            phone=new_user.phone,
            role=new_user.role,
            identifier_code=new_user.identifier_code,
            is_verified=new_user.is_verified,
            email_verified=new_user.email_verified,
            phone_verified=new_user.phone_verified,
        ),
        "token": token,
    }


@router.post("/resend-registration-otp")
@router.post("/resend-email-otp")
def resend_registration_otp(payload: ResendOtpRequest, db: Session = Depends(get_db)):
    """Resend a new 6-digit registration OTP via SMTP with 30s cooldown enforcement (Rule 3, 5)."""
    target_ident = payload.effective_identifier
    if not target_ident:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email address is required.")

    clean_email = target_ident.strip().lower()

    # Find last OTP to extract pending registration payload
    last_otp = otp_repo.get_latest_otp(db, clean_email, "REGISTRATION", channel="EMAIL")

    if not last_otp or not last_otp.payload:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No pending registration found for this email. Please register first.",
        )

    # Check 30s cooldown (Rule 3, 5, 11)
    now = datetime.now(timezone.utc)
    last_sent = last_otp.last_sent_at.replace(tzinfo=timezone.utc) if last_otp.last_sent_at.tzinfo is None else last_otp.last_sent_at
    elapsed = (now - last_sent).total_seconds()
    if elapsed < 30:
        remaining = int(30 - elapsed)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Please wait {remaining} seconds before requesting a new verification code.",
        )

    pending_data = json.loads(last_otp.payload)
    # create_otp immediately invalidates the previous OTP and creates a fresh one with 5-minute expiry (Rule 5, 6, 12)
    new_otp = otp_repo.create_otp(
        db=db,
        identifier=clean_email,
        purpose="REGISTRATION",
        channel="EMAIL",
        payload_data=pending_data,
        expires_in_minutes=settings.OTP_EXPIRE_MINUTES,
    )

    try:
        send_registration_otp_email(
            to_email=clean_email,
            otp_code=new_otp.otp_code,
            user_name=pending_data.get("name"),
        )
    except EmailDeliveryError as exc:
        logger.error("[AUTH] Resend SMTP failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to send verification code. Please check the email service configuration.",
        )

    return {
        "success": True,
        "message": "Verification code sent to your email. Please check your inbox and spam folder.",
        "channel": "EMAIL",
        "email": clean_email,
        "expires_in_minutes": settings.OTP_EXPIRE_MINUTES,
        "cooldown_seconds": 30,
    }


# -----------------------------------------------------------------------------
# LOGIN & SESSION ENDPOINTS
# -----------------------------------------------------------------------------

@router.post("/login")
def login_endpoint(payload: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate registered user via email or username against local database."""
    ident = payload.effective_identifier
    if not ident:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email or username is required.")

    # Lookup user by normalized email or username
    user = None
    if "@" in ident:
        user = user_repo.get_by_email(db, ident.strip().lower())
    else:
        user = user_repo.get_by_username(db, ident.strip())
        if not user:
            user = user_repo.get_by_phone(db, ident.strip())
        if not user:
            user = user_repo.get_by_identifier(db, ident.strip())

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials. Please check your username/email and password.",
        )

    # Validate Role Match if role supplied during login
    if payload.role:
        clean_requested_role = payload.role.strip().upper()
        if clean_requested_role in ("PATIENT", "CAREGIVER", "DOCTOR") and clean_requested_role != user.role.upper():
            role_title = user.role.capitalize()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"This email is registered as a {role_title} account. Please select the correct role.",
            )

    if not user.hashed_password or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials. Please check your username/email and password.",
        )

    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Please verify your email before logging in.",
        )

    token = secrets.token_urlsafe(32)

    return {
        "success": True,
        "message": "Authentication successful.",
        "user": UserDTO(
            id=user.id,
            name=user.name,
            username=user.username,
            email=user.email,
            phone=user.phone,
            role=user.role,
            identifier_code=user.identifier_code,
            is_verified=user.is_verified,
            email_verified=user.email_verified,
            phone_verified=user.phone_verified,
        ),
        "token": token,
    }


# -----------------------------------------------------------------------------
# FORGOT PASSWORD & RESET FLOW (REAL SMTP OTP)
# -----------------------------------------------------------------------------

@router.post("/forgot-password")
def forgot_password_endpoint(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    """Generate 6-digit password reset OTP and dispatch via Gmail SMTP."""
    target_ident = payload.effective_identifier
    if not target_ident:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email address is required.")

    user = None
    if "@" in target_ident:
        user = user_repo.get_by_email(db, target_ident.strip().lower())
    else:
        user = user_repo.get_by_username(db, target_ident.strip())
        if not user:
            user = user_repo.get_by_phone(db, target_ident.strip())
        if not user:
            user = user_repo.get_by_identifier(db, target_ident.strip())

    if not user or not user.email:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No registered account found with this email address.",
        )

    # Check 30s cooldown for password reset (Rule 3, 5, 11)
    last_reset_otp = otp_repo.get_latest_otp(db, user.email, "PASSWORD_RESET", channel="EMAIL")
    if last_reset_otp and last_reset_otp.last_sent_at:
        now = datetime.now(timezone.utc)
        last_sent = last_reset_otp.last_sent_at.replace(tzinfo=timezone.utc) if last_reset_otp.last_sent_at.tzinfo is None else last_reset_otp.last_sent_at
        elapsed = (now - last_sent).total_seconds()
        if elapsed < 30:
            remaining = int(30 - elapsed)
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Please wait {remaining} seconds before requesting a new verification code.",
            )

    otp_rec = otp_repo.create_otp(
        db=db,
        identifier=user.email,
        purpose="PASSWORD_RESET",
        channel="EMAIL",
        payload_data={"user_id": user.id, "email": user.email},
        expires_in_minutes=settings.OTP_EXPIRE_MINUTES,
    )

    try:
        send_password_reset_otp_email(
            to_email=user.email,
            otp_code=otp_rec.otp_code,
            user_name=user.name,
        )
    except EmailDeliveryError as exc:
        logger.error("[AUTH] Forgot password SMTP failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to send verification code. Please check the email service configuration.",
        )

    return {
        "success": True,
        "message": "Verification code sent to your email. Please check your inbox and spam folder.",
        "channel": "EMAIL",
        "email": user.email,
        "expires_in_minutes": settings.OTP_EXPIRE_MINUTES,
        "cooldown_seconds": 30,
    }


@router.post("/verify-reset-otp")
def verify_reset_otp_endpoint(payload: VerifyResetOtpRequest, db: Session = Depends(get_db)):
    """Verify 6-digit reset OTP and issue single-use reset token."""
    target_ident = payload.effective_identifier
    code = payload.effective_code

    if not target_ident:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email address is required.")
    if not code:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Please enter the 6-digit verification code.")

    clean_email = target_ident.strip().lower()
    active_otp = otp_repo.get_active_otp(db, clean_email, "PASSWORD_RESET", channel="EMAIL")

    if not active_otp:
        # Rule 10: Old OTP
        if otp_repo.is_previous_otp(db, clean_email, "PASSWORD_RESET", code):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This verification code is no longer valid. Please use the latest code.",
            )
        latest_any = otp_repo.get_latest_otp(db, clean_email, "PASSWORD_RESET", channel="EMAIL")
        if latest_any:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Verification code expired. Please request a new code.",
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification code. Please try again.",
        )

    now = datetime.now(timezone.utc)
    expires_at = active_otp.expires_at.replace(tzinfo=timezone.utc) if active_otp.expires_at.tzinfo is None else active_otp.expires_at

    # Rule 9 & 10: Expiration check
    if now > expires_at:
        if active_otp.otp_code == code:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Verification code expired. Please request a new code.",
            )
        if otp_repo.is_previous_otp(db, clean_email, "PASSWORD_RESET", code, latest_id=active_otp.id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This verification code is no longer valid. Please use the latest code.",
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification code. Please try again.",
        )

    if active_otp.attempts >= 5:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Maximum verification attempts exceeded. Please request a new code.",
        )

    if active_otp.otp_code != code:
        otp_repo.increment_attempts(db, active_otp)
        # Rule 10: Old OTP after requesting a new one
        if otp_repo.is_previous_otp(db, clean_email, "PASSWORD_RESET", code, latest_id=active_otp.id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This verification code is no longer valid. Please use the latest code.",
            )
        # Rule 8: Incorrect OTP
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification code. Please try again.",
        )

    reset_token = secrets.token_urlsafe(32)
    otp_repo.set_reset_session_token(db, active_otp, reset_token)
    otp_repo.consume_otp(db, active_otp)

    return {
        "success": True,
        "message": "Reset verification code accepted.",
        "reset_token": reset_token,
    }


@router.post("/reset-password")
def reset_password_endpoint(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    """Reset user password using verified reset token."""
    if payload.new_password != payload.confirm_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Passwords do not match.")

    complexity_error = validate_password_complexity(payload.new_password)
    if complexity_error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=complexity_error)

    otp = otp_repo.get_by_reset_token(db, payload.reset_token)
    if not otp:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset session. Please request a new password reset code.",
        )

    target_ident = otp.email or otp.identifier
    user = user_repo.get_by_email(db, target_ident)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User account not found.")

    user.hashed_password = hash_password(payload.new_password)
    otp.reset_token = None
    db.commit()

    return {
        "success": True,
        "message": "Password reset successfully. You may now log in with your new password.",
    }


# -----------------------------------------------------------------------------
# SERVICE STATUS & DIAGNOSTICS
# -----------------------------------------------------------------------------

@router.get("/email-service-status")
def get_email_service_status():
    """Retrieve safe SMTP status without leaking credentials."""
    return {
        "configured": settings.is_smtp_configured,
        "provider": "Gmail SMTP",
        "host": settings.SMTP_HOST,
        "port": settings.SMTP_PORT,
        "diagnostics": settings.smtp_diagnostics,
    }


@router.post("/test-email")
def test_email_endpoint(payload: EmailTestRequest):
    """Send SMTP diagnostic test email."""
    try:
        send_test_email(payload.email)
        return {
            "success": True,
            "message": f"Test email sent successfully to {payload.email}",
            "diagnostics": settings.smtp_diagnostics,
        }
    except EmailDeliveryError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        )


@router.post("/validate-password")
def validate_password_endpoint(payload: ValidatePasswordRequest):
    """Validate a password against clinical 5-point complexity requirements."""
    error = validate_password_complexity(payload.password)
    return {
        "valid": error is None,
        "error": error,
        "criteria": {
            "min_length_8": len(payload.password) >= 8,
            "has_uppercase": bool(re.search(r"[A-Z]", payload.password)),
            "has_lowercase": bool(re.search(r"[a-z]", payload.password)),
            "has_number": bool(re.search(r"[0-9]", payload.password)),
            "has_special": bool(re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>\/?~`]", payload.password)),
        },
    }



@router.post("/logout")
def logout():
    """Terminate the current active session."""
    return {"success": True, "message": "Session terminated successfully."}


@router.get("/demo-accounts")
def get_demo_accounts():
    """Retrieve preconfigured demo accounts for test/clinical simulation."""
    return {
        "success": True,
        "accounts": [
            {
                "name": "Alex Morgan",
                "username": "patient",
                "email": "patient@eyespeak.local",
                "role": "PATIENT",
                "identifier_code": "P-101",
            },
            {
                "name": "Nurse Rachel Adams",
                "username": "caregiver",
                "email": "caregiver@eyespeak.local",
                "role": "CAREGIVER",
                "identifier_code": "CG-204",
            },
            {
                "name": "Dr. Ethan Hayes",
                "username": "doctor",
                "email": "doctor@eyespeak.local",
                "role": "DOCTOR",
                "identifier_code": "DOC-501",
            },
        ],
    }

