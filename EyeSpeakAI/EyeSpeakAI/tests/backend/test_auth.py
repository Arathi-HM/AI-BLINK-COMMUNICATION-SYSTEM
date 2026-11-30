"""Tests for Real Backend SMTP OTP Authentication, Registration, Password Complexity, Password Reset, and Demo Accounts."""

from datetime import datetime, timedelta, timezone
import unittest.mock as mock
import uuid
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api.v1.endpoints.auth import validate_password_complexity
from app.db.init_db import setup_database
from app.db.repositories.otp_repo import otp_repo
from app.db.repositories.user_repo import hash_password, verify_password, user_repo
from app.db.session import SessionLocal

# Ensure DB schema and seeds are active
setup_database()

client = TestClient(app)


def test_password_hashing_and_verification():
    """Verify PBKDF2 password hashing works and detects correct vs incorrect passwords."""
    password = "SecurePassword123!"
    hashed = hash_password(password)
    assert "$" in hashed
    assert verify_password(password, hashed) is True
    assert verify_password("WrongPassword", hashed) is False


def test_password_complexity_validator():
    """Verify password complexity validation rules (>= 8 chars, uppercase, lowercase, digit, special char)."""
    # Too short (< 8 chars)
    assert validate_password_complexity("Short1!") is not None
    # Missing uppercase
    assert validate_password_complexity("nouppercase123!") is not None
    # Missing lowercase
    assert validate_password_complexity("NOLOWERCASE123!") is not None
    # Missing digit
    assert validate_password_complexity("NoDigitsHere!@#") is not None
    # Missing special character
    assert validate_password_complexity("NoSpecialChar123") is not None
    # Valid password
    assert validate_password_complexity("ValidPassw0rd!") is None
    assert validate_password_complexity("Doctor@2026") is None


def test_validate_password_endpoint():
    """Test the POST /api/v1/auth/validate-password endpoint."""
    res_valid = client.post("/api/v1/auth/validate-password", json={"password": "ValidPassword123!"})
    assert res_valid.status_code == 200
    assert res_valid.json()["valid"] is True

    res_invalid = client.post("/api/v1/auth/validate-password", json={"password": "short"})
    assert res_invalid.status_code == 200
    assert res_invalid.json()["valid"] is False
    assert res_invalid.json()["error"] is not None


def test_email_service_status_endpoint():
    """Verify SMTP email service status endpoint returns safe diagnostic parameters without leaking credentials."""
    response = client.get("/api/v1/auth/email-service-status")
    assert response.status_code == 200
    data = response.json()
    assert "configured" in data
    assert data["provider"] == "Gmail SMTP"
    assert "diagnostics" in data
    assert "SMTP_PASSWORD" in data["diagnostics"]


def test_demo_accounts_endpoint():
    """Verify preconfigured demo accounts list is returned."""
    response = client.get("/api/v1/auth/demo-accounts")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert len(data["accounts"]) == 3
    roles = [a["role"] for a in data["accounts"]]
    assert "PATIENT" in roles
    assert "CAREGIVER" in roles
    assert "DOCTOR" in roles


@mock.patch("app.api.v1.endpoints.auth.send_registration_otp_email")
def test_registration_and_otp_verification_flow(mock_send_email):
    """Test full registration flow: Register -> Receive 6-digit SMTP OTP -> Verify OTP -> User Created in DB."""
    mock_send_email.return_value = True
    unique_email = f"patient_{uuid.uuid4().hex[:8]}@hospital.local"
    unique_username = f"user_{uuid.uuid4().hex[:6]}"
    password = "SecurePatient@2026"

    reg_payload = {
        "name": "Sarah Connor",
        "username": unique_username,
        "email": unique_email,
        "phone": f"+1555{uuid.uuid4().int % 10000000:07d}",
        "password": password,
        "confirm_password": password,
        "role": "PATIENT",
        "channel": "EMAIL",
    }

    # 1. Dispatch registration request
    res = client.post("/api/v1/auth/register", json=reg_payload)
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["requires_otp"] is True
    assert data["email"] == unique_email

    # Email dispatcher was called
    assert mock_send_email.called

    # User must NOT exist in DB yet (pending verification)
    with SessionLocal() as db:
        user_before = user_repo.get_by_email(db, unique_email)
        assert user_before is None

        # OTP record must exist in DB
        otp_record = otp_repo.get_active_otp(db, unique_email, "REGISTRATION", channel="EMAIL")
        assert otp_record is not None
        assert len(otp_record.otp_code) == 6
        otp_code = otp_record.otp_code

    # 2. Verify with wrong OTP code (should fail)
    res_fail = client.post(
        "/api/v1/auth/verify-registration-otp",
        json={"email": unique_email, "otp_code": "000000", "channel": "EMAIL"},
    )
    assert res_fail.status_code == 400
    assert "invalid" in res_fail.json()["detail"].lower()

    # 3. Verify with correct OTP code
    res_verify = client.post(
        "/api/v1/auth/verify-registration-otp",
        json={"email": unique_email, "otp_code": otp_code, "channel": "EMAIL"},
    )
    assert res_verify.status_code == 200
    verify_data = res_verify.json()
    assert verify_data["success"] is True
    assert verify_data["user"]["email"] == unique_email
    assert verify_data["user"]["role"] == "PATIENT"
    assert verify_data["user"]["is_verified"] is True
    assert "token" in verify_data

    # User MUST now exist in DB and password must verify
    with SessionLocal() as db:
        user_after = user_repo.get_by_email(db, unique_email)
        assert user_after is not None
        assert user_after.name == "Sarah Connor"
        assert verify_password(password, user_after.hashed_password) is True

    # 4. Login with registered credentials
    res_login = client.post(
        "/api/v1/auth/login",
        json={"identifier": unique_email, "password": password},
    )
    assert res_login.status_code == 200
    login_data = res_login.json()
    assert login_data["success"] is True
    assert login_data["user"]["email"] == unique_email

    # Also login with username
    res_login_user = client.post(
        "/api/v1/auth/login",
        json={"identifier": unique_username, "password": password},
    )
    assert res_login_user.status_code == 200


@mock.patch("app.api.v1.endpoints.auth.send_registration_otp_email")
def test_resend_otp_cooldown(mock_send_email):
    """Test 60-second cooldown on OTP resend."""
    mock_send_email.return_value = True
    unique_email = f"cooldown_{uuid.uuid4().hex[:8]}@hospital.local"
    password = "CooldownPassword@2026"

    # Register
    client.post(
        "/api/v1/auth/register",
        json={
            "name": "Cooldown Test",
            "email": unique_email,
            "password": password,
            "confirm_password": password,
            "role": "CAREGIVER",
        },
    )

    # Immediately attempt resend -> Should be HTTP 429 Too Many Requests
    res_resend = client.post(
        "/api/v1/auth/resend-registration-otp",
        json={"email": unique_email, "channel": "EMAIL"},
    )
    assert res_resend.status_code == 429
    assert "wait" in res_resend.json()["detail"].lower()


@mock.patch("app.api.v1.endpoints.auth.send_password_reset_otp_email")
@mock.patch("app.api.v1.endpoints.auth.send_registration_otp_email")
def test_forgot_and_reset_password_flow(mock_reg_email, mock_reset_email):
    """Test password reset: Request Reset OTP -> Verify OTP -> Receive Reset Token -> Set New Password -> Login."""
    mock_reg_email.return_value = True
    mock_reset_email.return_value = True
    unique_email = f"reset_{uuid.uuid4().hex[:8]}@hospital.local"
    old_password = "OldPassword@123"
    new_password = "NewSecurePassword@456"

    # 1. Register & verify user
    client.post(
        "/api/v1/auth/register",
        json={
            "name": "Reset User",
            "email": unique_email,
            "password": old_password,
            "confirm_password": old_password,
            "role": "DOCTOR",
        },
    )
    with SessionLocal() as db:
        otp = otp_repo.get_active_otp(db, unique_email, "REGISTRATION")
        otp_code = otp.otp_code

    client.post(
        "/api/v1/auth/verify-registration-otp",
        json={"email": unique_email, "otp_code": otp_code},
    )

    # 2. Request Password Reset OTP
    res_forgot = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": unique_email, "channel": "EMAIL"},
    )
    assert res_forgot.status_code == 200
    assert res_forgot.json()["success"] is True
    assert mock_reset_email.called

    # Extract Reset OTP from DB
    with SessionLocal() as db:
        reset_otp = otp_repo.get_active_otp(db, unique_email, "PASSWORD_RESET")
        assert reset_otp is not None
        reset_code = reset_otp.otp_code

    # 3. Verify Reset OTP -> Obtain single-use reset token
    res_v_reset = client.post(
        "/api/v1/auth/verify-reset-otp",
        json={"email": unique_email, "otp_code": reset_code, "channel": "EMAIL"},
    )
    assert res_v_reset.status_code == 200
    reset_token = res_v_reset.json()["reset_token"]
    assert len(reset_token) > 10

    # 4. Set New Password with reset token
    res_new_pass = client.post(
        "/api/v1/auth/reset-password",
        json={
            "email": unique_email,
            "reset_token": reset_token,
            "new_password": new_password,
            "confirm_password": new_password,
        },
    )
    assert res_new_pass.status_code == 200
    assert res_new_pass.json()["success"] is True

    # 5. Old password must fail login
    res_old_login = client.post(
        "/api/v1/auth/login",
        json={"identifier": unique_email, "password": old_password},
    )
    assert res_old_login.status_code == 401

    # 6. New password must succeed login
    res_new_login = client.post(
        "/api/v1/auth/login",
        json={"identifier": unique_email, "password": new_password},
    )
    assert res_new_login.status_code == 200
    assert res_new_login.json()["user"]["email"] == unique_email


def test_logout_endpoint():
    """Test the POST /api/v1/auth/logout endpoint."""
    res = client.post("/api/v1/auth/logout")
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert "terminated" in data["message"].lower()
