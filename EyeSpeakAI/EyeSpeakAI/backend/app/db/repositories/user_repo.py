"""User Repository with Secure Password Hashing and Authentication Methods."""

from datetime import datetime, timedelta, timezone
import hashlib
import os
import secrets
from typing import Optional
from sqlalchemy.orm import Session

from app.db.repositories.base import BaseRepository
from app.models.user import User


def hash_password(password: str) -> str:
    """Securely hash a password using PBKDF2-HMAC-SHA256 with a cryptographic salt."""
    salt = secrets.token_hex(16)
    key = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        iterations=100000,
    )
    return f"{salt}${key.hex()}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against the stored salt$hash string."""
    try:
        salt, stored_hash = hashed_password.split('$', 1)
        key = hashlib.pbkdf2_hmac(
            'sha256',
            plain_password.encode('utf-8'),
            salt.encode('utf-8'),
            iterations=100000,
        )
        return secrets.compare_digest(key.hex(), stored_hash)
    except Exception:
        return False


class UserRepository(BaseRepository[User]):
    """Data access layer for User entities supporting Email and Phone authentication."""

    def __init__(self):
        super().__init__(User)

    def get_by_firebase_uid(self, db: Session, uid: Optional[str]) -> Optional[User]:
        """Retrieve user by Firebase UID."""
        if not uid or not uid.strip():
            return None
        return db.query(User).filter(User.firebase_uid == uid.strip()).first()

    def sync_firebase_user(
        self,
        db: Session,
        firebase_uid: str,
        name: str,
        username: Optional[str] = None,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        role: str = "PATIENT",
        is_verified: bool = True,
        email_verified: bool = False,
        phone_verified: bool = False,
        identifier_code: Optional[str] = None,
    ) -> User:
        """Create or update user profile linked to a Firebase UID."""
        clean_uid = firebase_uid.strip()
        user = self.get_by_firebase_uid(db, clean_uid)
        
        # If not found by UID, check by email or phone to link existing profile
        if not user and email:
            user = self.get_by_email(db, email)
        if not user and phone:
            user = self.get_by_phone(db, phone)
        if not user and username:
            user = self.get_by_username(db, username)

        clean_role = (role or "PATIENT").upper().strip()
        if clean_role not in ("PATIENT", "CAREGIVER", "DOCTOR"):
            clean_role = "PATIENT"

        if not identifier_code:
            if clean_role == "PATIENT":
                identifier_code = f"P-{clean_uid[-4:].upper()}"
            elif clean_role == "CAREGIVER":
                identifier_code = f"CG-{clean_uid[-4:].upper()}"
            else:
                identifier_code = f"DOC-{clean_uid[-4:].upper()}"

        if user:
            user.firebase_uid = clean_uid
            if name:
                user.name = name.strip()
            if username:
                user.username = username.strip()
            if email:
                user.email = email.strip().lower()
            if phone:
                user.phone = phone.strip()
            if role:
                user.role = clean_role
            user.is_verified = is_verified or user.is_verified
            user.email_verified = email_verified or user.email_verified
            user.phone_verified = phone_verified or user.phone_verified
            db.commit()
            db.refresh(user)
            return user

        new_user = User(
            firebase_uid=clean_uid,
            name=name.strip() if name else "EyeSpeak User",
            username=username.strip() if username else None,
            email=email.strip().lower() if email else None,
            phone=phone.strip() if phone else None,
            hashed_password="FIREBASE_MANAGED_AUTH",
            role=clean_role,
            identifier_code=identifier_code,
            is_verified=is_verified,
            email_verified=email_verified,
            phone_verified=phone_verified,
            verification_method="EMAIL" if email else ("SMS" if phone else "FIREBASE"),
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user

    def get_by_email(self, db: Session, email: Optional[str]) -> Optional[User]:
        """Retrieve user by case-insensitive normalized email."""
        if not email or not email.strip():
            return None
        from sqlalchemy import func
        clean_email = email.strip().lower()
        return db.query(User).filter(func.lower(User.email) == clean_email).first()

    def get_by_phone(self, db: Session, phone: Optional[str]) -> Optional[User]:
        """Retrieve user by phone number."""
        if not phone or not phone.strip():
            return None
        clean_phone = phone.strip()
        user = db.query(User).filter(User.phone == clean_phone).first()
        if not user:
            # Also search without '+' or with spaces stripped
            digits_only = "".join(filter(str.isdigit, clean_phone))
            if digits_only:
                users = db.query(User).filter(User.phone.isnot(None)).all()
                for u in users:
                    if u.phone and "".join(filter(str.isdigit, u.phone)) == digits_only:
                        return u
        return user

    def get_by_username(self, db: Session, username: Optional[str]) -> Optional[User]:
        """Retrieve user by case-insensitive normalized username."""
        if not username or not username.strip():
            return None
        from sqlalchemy import func
        clean_username = username.strip().lower()
        return db.query(User).filter(func.lower(User.username) == clean_username).first()

    def get_by_identifier(self, db: Session, identifier: str) -> Optional[User]:
        """Retrieve user by username, email, phone, code, or name."""
        if not identifier or not identifier.strip():
            return None
        from sqlalchemy import func
        ident = identifier.strip()

        # 1. Match email
        if "@" in ident:
            user = self.get_by_email(db, ident.lower())
            if user:
                return user

        # 2. Match username
        user = self.get_by_username(db, ident)
        if user:
            return user

        # 3. Match phone
        user = self.get_by_phone(db, ident)
        if user:
            return user

        # 4. Match email (even without @)
        user = self.get_by_email(db, ident.lower())
        if user:
            return user

        # 5. Match identifier code
        user = db.query(User).filter(func.lower(User.identifier_code) == ident.lower()).first()
        if user:
            return user

        # 6. Match name
        user = db.query(User).filter(func.lower(User.name) == ident.lower()).first()
        return user

    def get_by_username_or_email(self, db: Session, identifier: str) -> Optional[User]:
        """Retrieve user by email, username, phone, or name (alias for get_by_identifier)."""
        return self.get_by_identifier(db, identifier)

    def get_by_verification_token(self, db: Session, token: str) -> Optional[User]:
        """Retrieve user by email verification token."""
        if not token or not token.strip():
            return None
        return db.query(User).filter(User.verification_token == token.strip()).first()

    def get_by_reset_token(self, db: Session, token: str) -> Optional[User]:
        """Retrieve user by password reset token."""
        if not token or not token.strip():
            return None
        return db.query(User).filter(User.reset_token == token.strip()).first()

    def create_verified_user(
        self,
        db: Session,
        name: str,
        hashed_password: str,
        email: Optional[str] = None,
        username: Optional[str] = None,
        phone: Optional[str] = None,
        role: str = "PATIENT",
        identifier_code: Optional[str] = None,
        verification_method: str = "EMAIL",
    ) -> User:
        """Create a verified user directly with a pre-hashed password (used after OTP verification)."""
        clean_role = (role or "PATIENT").upper().strip()
        if clean_role not in ("PATIENT", "CAREGIVER", "DOCTOR"):
            clean_role = "PATIENT"

        clean_email = email.strip().lower() if email else None
        if clean_email:
            existing = self.get_by_email(db, clean_email)
            if existing:
                if existing.role.upper() != clean_role:
                    raise ValueError("This email address is already registered with another role. Please use a different email address.")
                raise ValueError("An account with this email address already exists. Please sign in instead.")

        if not identifier_code:
            code_suffix = secrets.token_hex(2).upper()
            if clean_role == "PATIENT":
                identifier_code = f"P-{code_suffix}"
            elif clean_role == "CAREGIVER":
                identifier_code = f"CG-{code_suffix}"
            else:
                identifier_code = f"DOC-{code_suffix}"

        user = User(
            name=name.strip(),
            username=username.strip() if username else None,
            email=clean_email,
            phone=phone.strip() if phone else None,
            hashed_password=hashed_password,
            role=clean_role,
            identifier_code=identifier_code,
            is_verified=True,
            email_verified=bool(clean_email),
            phone_verified=bool(phone) if verification_method == "SMS" else False,
            verification_method=verification_method,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def create_user(
        self,
        db: Session,
        name: str,
        password: str,
        email: Optional[str] = None,
        username: Optional[str] = None,
        phone: Optional[str] = None,
        role: str = "PATIENT",
        identifier_code: Optional[str] = None,
        is_verified: bool = False,
        email_verified: bool = False,
        phone_verified: bool = False,
        verification_method: Optional[str] = None,
        verification_token: Optional[str] = None,
        verification_token_expires_at: Optional[datetime] = None,
    ) -> User:
        """Create a new user with securely hashed password and verification state."""
        clean_role = (role or "PATIENT").upper().strip()
        if clean_role not in ("PATIENT", "CAREGIVER", "DOCTOR"):
            clean_role = "PATIENT"

        clean_email = email.strip().lower() if email else None
        if clean_email:
            existing = self.get_by_email(db, clean_email)
            if existing:
                if existing.role.upper() != clean_role:
                    raise ValueError("This email address is already registered with another role. Please use a different email address.")
                raise ValueError("An account with this email address already exists. Please sign in instead.")

        ev = email_verified or (is_verified and bool(clean_email))
        pv = phone_verified or (is_verified and bool(phone))
        vm = verification_method or ("EMAIL" if clean_email else ("SMS" if phone else None))

        user = User(
            name=name.strip(),
            username=username.strip() if username else None,
            email=clean_email,
            phone=phone.strip() if phone else None,
            hashed_password=hash_password(password),
            role=clean_role,
            identifier_code=identifier_code.strip() if identifier_code else None,
            is_verified=is_verified,
            email_verified=ev,
            phone_verified=pv,
            verification_method=vm,
            verification_token=verification_token,
            verification_token_expires_at=verification_token_expires_at,
            last_verification_sent_at=datetime.now(timezone.utc) if verification_token else None,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def set_verification_token(
        self,
        db: Session,
        user: User,
        token: str,
        expires_in_hours: int = 24,
    ) -> User:
        """Update a user's email verification token and expiration."""
        now = datetime.now(timezone.utc)
        user.verification_token = token
        user.verification_token_expires_at = now + timedelta(hours=expires_in_hours)
        user.last_verification_sent_at = now
        db.commit()
        db.refresh(user)
        return user

    def set_reset_token(
        self,
        db: Session,
        user: User,
        token: str,
        expires_in_hours: int = 1,
    ) -> User:
        """Update a user's password reset token and expiration."""
        now = datetime.now(timezone.utc)
        user.reset_token = token
        user.reset_token_expires_at = now + timedelta(hours=expires_in_hours)
        db.commit()
        db.refresh(user)
        return user

    def verify_user_email(self, db: Session, user: User) -> User:
        """Mark user account as verified and clear verification tokens."""
        user.is_verified = True
        user.verification_token = None
        user.verification_token_expires_at = None
        db.commit()
        db.refresh(user)
        return user

    def reset_user_password(self, db: Session, user: User, new_password: str) -> User:
        """Update password, clear reset token, and ensure user is verified."""
        user.hashed_password = hash_password(new_password)
        user.reset_token = None
        user.reset_token_expires_at = None
        user.is_verified = True  # Password reset via verified channel also validates ownership
        db.commit()
        db.refresh(user)
        return user

    def authenticate(self, db: Session, identifier: str, password: str) -> Optional[User]:
        """Authenticate user by username, email, phone, or code and password."""
        user = self.get_by_identifier(db, identifier)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user


user_repo = UserRepository()
