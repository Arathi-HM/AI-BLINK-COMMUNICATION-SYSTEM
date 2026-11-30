"""Comprehensive Tests for Global Unique Email Across All Roles (Patient, Caregiver, Doctor).

Verifies all 10 user requirements:
1. Create Patient account with: patient@example.com -> ALLOWED.
2. Try creating Caregiver account with: patient@example.com -> BLOCKED with cross-role error.
3. Try creating Doctor account with: patient@example.com -> BLOCKED with cross-role error.
4. Create Doctor account with: doctor@example.com -> ALLOWED.
5. Create Caregiver account with: caregiver@example.com -> ALLOWED.
6. Login patient@example.com as Patient -> ALLOWED.
7. Login patient@example.com as Caregiver -> BLOCKED with role mismatch error.
8. Login patient@example.com as Doctor -> BLOCKED with role mismatch error.
9. Try Patient@Example.com when patient@example.com already exists -> BLOCKED (case-insensitive).
10. Try "  patient@example.com  " with spaces before/after -> BLOCKED.
11. Database constraint test: direct DB insert duplicate check.
"""

import unittest.mock as mock
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError

from app.main import app
from app.db.init_db import setup_database
from app.db.repositories.otp_repo import otp_repo
from app.db.repositories.user_repo import user_repo
from app.db.session import SessionLocal
from app.models.email_otp import EmailOtp
from app.models.user import User

# Ensure database tables and unique indexes are active
setup_database()
client = TestClient(app)

TEST_PASSWORD = "ClinicalPassword@2026"


@pytest.fixture(autouse=True)
def clean_test_accounts():
    """Clean up test accounts and pending OTPs before and after tests to ensure clean state."""
    emails_to_clean = [
        "patient@example.com",
        "doctor@example.com",
        "caregiver@example.com",
    ]
    with SessionLocal() as db:
        for em in emails_to_clean:
            u = user_repo.get_by_email(db, em)
            if u:
                db.delete(u)
        db.query(EmailOtp).filter(EmailOtp.identifier.in_(emails_to_clean)).delete(synchronize_session=False)
        db.commit()
    yield
    with SessionLocal() as db:
        for em in emails_to_clean:
            u = user_repo.get_by_email(db, em)
            if u:
                db.delete(u)
        db.query(EmailOtp).filter(EmailOtp.identifier.in_(emails_to_clean)).delete(synchronize_session=False)
        db.commit()


@mock.patch("app.api.v1.endpoints.auth.send_registration_otp_email")
def test_user_requirement_1_to_10_full_suite(mock_send_email):
    """Execute the full 10-step authentication & role uniqueness scenario."""
    mock_send_email.return_value = True

    # =========================================================================
    # STEP 1: Create Patient account with patient@example.com -> ALLOWED
    # =========================================================================
    res_reg_patient = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Jane Patient",
            "email": "patient@example.com",
            "password": TEST_PASSWORD,
            "confirm_password": TEST_PASSWORD,
            "role": "PATIENT",
        },
    )
    assert res_reg_patient.status_code == 200
    assert res_reg_patient.json()["success"] is True

    # Retrieve OTP and verify to activate the Patient account
    with SessionLocal() as db:
        patient_otp = otp_repo.get_active_otp(db, "patient@example.com", "REGISTRATION")
        assert patient_otp is not None
        otp_code = patient_otp.otp_code

    res_verify_patient = client.post(
        "/api/v1/auth/verify-registration-otp",
        json={"email": "patient@example.com", "otp_code": otp_code},
    )
    assert res_verify_patient.status_code == 200
    assert res_verify_patient.json()["success"] is True
    assert res_verify_patient.json()["user"]["role"] == "PATIENT"

    # =========================================================================
    # STEP 2: Try creating Caregiver account with patient@example.com -> BLOCKED
    # =========================================================================
    res_reg_cg_conflict = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Jane Caregiver",
            "email": "patient@example.com",
            "password": TEST_PASSWORD,
            "confirm_password": TEST_PASSWORD,
            "role": "CAREGIVER",
        },
    )
    assert res_reg_cg_conflict.status_code == 400
    detail = res_reg_cg_conflict.json()["detail"]
    assert "already registered with another role" in detail
    assert "different email address" in detail

    # =========================================================================
    # STEP 3: Try creating Doctor account with patient@example.com -> BLOCKED
    # =========================================================================
    res_reg_doc_conflict = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Dr. Jane",
            "email": "patient@example.com",
            "password": TEST_PASSWORD,
            "confirm_password": TEST_PASSWORD,
            "role": "DOCTOR",
        },
    )
    assert res_reg_doc_conflict.status_code == 400
    detail = res_reg_doc_conflict.json()["detail"]
    assert "already registered with another role" in detail
    assert "different email address" in detail

    # =========================================================================
    # STEP 4: Create Doctor account with doctor@example.com -> ALLOWED
    # =========================================================================
    res_reg_doc = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Dr. Strange",
            "email": "doctor@example.com",
            "password": TEST_PASSWORD,
            "confirm_password": TEST_PASSWORD,
            "role": "DOCTOR",
        },
    )
    assert res_reg_doc.status_code == 200
    with SessionLocal() as db:
        doc_otp = otp_repo.get_active_otp(db, "doctor@example.com", "REGISTRATION")
        assert doc_otp is not None
        doc_code = doc_otp.otp_code

    res_verify_doc = client.post(
        "/api/v1/auth/verify-registration-otp",
        json={"email": "doctor@example.com", "otp_code": doc_code},
    )
    assert res_verify_doc.status_code == 200
    assert res_verify_doc.json()["user"]["role"] == "DOCTOR"

    # =========================================================================
    # STEP 5: Create Caregiver account with caregiver@example.com -> ALLOWED
    # =========================================================================
    res_reg_cg = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Nurse Joy",
            "email": "caregiver@example.com",
            "password": TEST_PASSWORD,
            "confirm_password": TEST_PASSWORD,
            "role": "CAREGIVER",
        },
    )
    assert res_reg_cg.status_code == 200
    with SessionLocal() as db:
        cg_otp = otp_repo.get_active_otp(db, "caregiver@example.com", "REGISTRATION")
        assert cg_otp is not None
        cg_code = cg_otp.otp_code

    res_verify_cg = client.post(
        "/api/v1/auth/verify-registration-otp",
        json={"email": "caregiver@example.com", "otp_code": cg_code},
    )
    assert res_verify_cg.status_code == 200
    assert res_verify_cg.json()["user"]["role"] == "CAREGIVER"

    # =========================================================================
    # STEP 6: Login patient@example.com as Patient -> ALLOWED
    # =========================================================================
    res_login_patient_ok = client.post(
        "/api/v1/auth/login",
        json={
            "identifier": "patient@example.com",
            "password": TEST_PASSWORD,
            "role": "PATIENT",
        },
    )
    assert res_login_patient_ok.status_code == 200
    assert res_login_patient_ok.json()["success"] is True
    assert res_login_patient_ok.json()["user"]["role"] == "PATIENT"

    # =========================================================================
    # STEP 7: Login patient@example.com as Caregiver -> BLOCKED with role mismatch
    # =========================================================================
    res_login_patient_as_cg = client.post(
        "/api/v1/auth/login",
        json={
            "identifier": "patient@example.com",
            "password": TEST_PASSWORD,
            "role": "CAREGIVER",
        },
    )
    assert res_login_patient_as_cg.status_code == 400
    assert res_login_patient_as_cg.json()["detail"] == (
        "This email is registered as a Patient account. Please select the correct role."
    )

    # =========================================================================
    # STEP 8: Login patient@example.com as Doctor -> BLOCKED with role mismatch
    # =========================================================================
    res_login_patient_as_doc = client.post(
        "/api/v1/auth/login",
        json={
            "identifier": "patient@example.com",
            "password": TEST_PASSWORD,
            "role": "DOCTOR",
        },
    )
    assert res_login_patient_as_doc.status_code == 400
    assert res_login_patient_as_doc.json()["detail"] == (
        "This email is registered as a Patient account. Please select the correct role."
    )

    # =========================================================================
    # STEP 9: Try Patient@Example.com when patient@example.com exists -> BLOCKED
    # =========================================================================
    # (a) Attempt registration with same role but mixed casing
    res_reg_case_same = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Jane Patient",
            "email": "Patient@Example.com",
            "password": TEST_PASSWORD,
            "confirm_password": TEST_PASSWORD,
            "role": "PATIENT",
        },
    )
    assert res_reg_case_same.status_code == 400
    assert "already exists" in res_reg_case_same.json()["detail"]

    # (b) Attempt registration with different role and mixed casing
    res_reg_case_diff = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Jane Patient",
            "email": "Patient@Example.com",
            "password": TEST_PASSWORD,
            "confirm_password": TEST_PASSWORD,
            "role": "CAREGIVER",
        },
    )
    assert res_reg_case_diff.status_code == 400
    assert "already registered with another role" in res_reg_case_diff.json()["detail"]

    # =========================================================================
    # STEP 10: Try the same email with spaces before/after -> BLOCKED
    # =========================================================================
    res_reg_spaces_same = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Jane Patient",
            "email": "   patient@example.com   ",
            "password": TEST_PASSWORD,
            "confirm_password": TEST_PASSWORD,
            "role": "PATIENT",
        },
    )
    assert res_reg_spaces_same.status_code == 400
    assert "already exists" in res_reg_spaces_same.json()["detail"]

    res_reg_spaces_diff = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Jane Patient",
            "email": "   patient@example.com   ",
            "password": TEST_PASSWORD,
            "confirm_password": TEST_PASSWORD,
            "role": "DOCTOR",
        },
    )
    assert res_reg_spaces_diff.status_code == 400
    assert "already registered with another role" in res_reg_spaces_diff.json()["detail"]

    # Also test login with leading/trailing spaces and mixed casing
    res_login_trimmed = client.post(
        "/api/v1/auth/login",
        json={
            "identifier": "  Patient@Example.com  ",
            "password": TEST_PASSWORD,
            "role": "PATIENT",
        },
    )
    assert res_login_trimmed.status_code == 200
    assert res_login_trimmed.json()["user"]["role"] == "PATIENT"

    res_login_trimmed_wrong_role = client.post(
        "/api/v1/auth/login",
        json={
            "identifier": "  Patient@Example.com  ",
            "password": TEST_PASSWORD,
            "role": "CAREGIVER",
        },
    )
    assert res_login_trimmed_wrong_role.status_code == 400
    assert res_login_trimmed_wrong_role.json()["detail"] == (
        "This email is registered as a Patient account. Please select the correct role."
    )


def test_caregiver_and_doctor_role_mismatch_messages():
    """Verify appropriate role mismatch message when Caregiver or Doctor accounts login with wrong role."""
    # Seed caregiver and doctor if needed
    with SessionLocal() as db:
        if not user_repo.get_by_email(db, "caregiver@example.com"):
            user_repo.create_verified_user(
                db, name="Nurse Joy", hashed_password="hashed_pw",
                email="caregiver@example.com", role="CAREGIVER"
            )
        if not user_repo.get_by_email(db, "doctor@example.com"):
            user_repo.create_verified_user(
                db, name="Dr. Strange", hashed_password="hashed_pw",
                email="doctor@example.com", role="DOCTOR"
            )

    # 1. Caregiver logging in with PATIENT role
    res_cg_as_pat = client.post(
        "/api/v1/auth/login",
        json={
            "identifier": "caregiver@example.com",
            "password": "any",
            "role": "PATIENT",
        },
    )
    assert res_cg_as_pat.status_code == 400
    assert res_cg_as_pat.json()["detail"] == (
        "This email is registered as a Caregiver account. Please select the correct role."
    )

    # 2. Doctor logging in with CAREGIVER role
    res_doc_as_cg = client.post(
        "/api/v1/auth/login",
        json={
            "identifier": "doctor@example.com",
            "password": "any",
            "role": "CAREGIVER",
        },
    )
    assert res_doc_as_cg.status_code == 400
    assert res_doc_as_cg.json()["detail"] == (
        "This email is registered as a Doctor account. Please select the correct role."
    )


def test_database_level_unique_email_constraint():
    """Verify database-level unique constraint prevents duplicate emails regardless of casing."""
    with SessionLocal() as db:
        # Existing user patient@example.com
        if not user_repo.get_by_email(db, "patient@example.com"):
            user_repo.create_verified_user(
                db, name="Jane", hashed_password="pwd", email="patient@example.com", role="PATIENT"
            )

        # Attempting direct repository insertion with duplicate email raises ValueError
        with pytest.raises(ValueError) as excinfo:
            user_repo.create_user(
                db=db,
                name="Duplicate User",
                password="Password123!",
                email="PATIENT@EXAMPLE.COM",
                role="CAREGIVER",
            )
        assert "already registered with another role" in str(excinfo.value)
