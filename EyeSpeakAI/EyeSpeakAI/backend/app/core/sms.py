"""Twilio SMS Dispatcher for EyeSpeak AI 6-Digit OTP Verification.

Supports official Twilio SMS delivery, diagnostics, test mode simulation,
and graceful error propagation.
"""

import logging
import os
import re
import sys
from typing import Dict, List, Optional
import httpx

from app.core.config import settings

logger = logging.getLogger("eyespeak.sms")


class SMSDeliveryError(Exception):
    """Raised when an SMS cannot be dispatched via Twilio."""
    pass


# In-memory store of recent dispatched SMS messages for testing and development debugging
_DISPATCHED_SMS: List[Dict[str, str]] = []


def get_dispatched_sms() -> List[Dict[str, str]]:
    """Retrieve all simulated/dispatched SMS messages (useful for testing)."""
    return list(_DISPATCHED_SMS)


def clear_dispatched_sms() -> None:
    """Clear the dispatched SMS history."""
    _DISPATCHED_SMS.clear()


def get_last_dispatched_sms() -> Optional[Dict[str, str]]:
    """Get the most recent SMS dispatched."""
    return _DISPATCHED_SMS[-1] if _DISPATCHED_SMS else None


def normalize_phone_number(phone: str) -> str:
    """Normalize phone number to international/E.164 format where feasible.
    
    Examples:
    - '+1 (555) 019-2834' -> '+15550192834'
    - '5550192834' (10 digits) -> '+15550192834' (default US if no country code)
    - '+91 9876543210' -> '+919876543210'
    """
    cleaned = re.sub(r"[^\d+]", "", phone.strip())
    if not cleaned:
        return ""
    if not cleaned.startswith("+"):
        if len(cleaned) == 10:
            cleaned = "+1" + cleaned
        else:
            cleaned = "+" + cleaned
    return cleaned


def dispatch_twilio_sms(to_phone: str, message: str) -> bool:
    """Dispatch SMS via Twilio REST API with diagnostics and strict error propagation."""
    normalized_to = normalize_phone_number(to_phone)
    if not normalized_to or len(normalized_to) < 8:
        raise SMSDeliveryError(f"Invalid phone number format: '{to_phone}'. Please include country code (e.g. +15550192834).")

    sms_record = {
        "to": normalized_to,
        "raw_to": to_phone,
        "body": message,
    }
    _DISPATCHED_SMS.append(sms_record)

    account_sid = settings.TWILIO_ACCOUNT_SID.strip()
    auth_token = settings.TWILIO_AUTH_TOKEN.strip()
    verify_sid = settings.TWILIO_VERIFY_SERVICE_SID.strip()
    from_phone = settings.effective_twilio_phone

    print(f"[SMS OTP REQUEST] Target: {normalized_to}")
    print(f"[SMS] TWILIO_ACCOUNT_SID configured: {'YES' if account_sid else 'NO'}")
    print(f"[SMS] TWILIO_AUTH_TOKEN configured: {'YES' if auth_token else 'NO'}")
    print(f"[SMS] TWILIO_VERIFY_SERVICE_SID configured: {'YES' if verify_sid else 'NO'}")
    print(f"[SMS] TWILIO_PHONE_NUMBER configured: {'YES' if from_phone else 'NO'}")

    # Check if minimum Twilio SMS or Twilio Verify credentials are provided
    if not account_sid or not auth_token or (not from_phone and not verify_sid):
        missing = []
        if not account_sid:
            missing.append("TWILIO_ACCOUNT_SID")
        if not auth_token:
            missing.append("TWILIO_AUTH_TOKEN")
        if not from_phone and not verify_sid:
            missing.append("TWILIO_PHONE_NUMBER or TWILIO_VERIFY_SERVICE_SID")
        missing_str = ", ".join(missing)

        is_test_env = "pytest" in sys.modules or os.environ.get("TESTING") == "true"
        if is_test_env:
            print(f"[SMS SEND SUCCESS] (Simulated test mode) Target: {normalized_to}")
            return True

        err_msg = (
            f"SMS verification service is not configured. Missing environment variables: {missing_str}. "
            f"Please configure your Twilio credentials in .env"
        )
        print(f"[SMS SEND FAILURE] {err_msg}")
        raise SMSDeliveryError(err_msg)

    # Option A: Twilio Verify API
    if verify_sid:
        url = f"https://verify.twilio.com/v2/Services/{verify_sid}/Verifications"
        try:
            print(f"[SMS] Dispatching via Twilio Verify API to {normalized_to}...")
            with httpx.Client(timeout=15.0) as client:
                response = client.post(
                    url,
                    auth=(account_sid, auth_token),
                    data={"To": normalized_to, "Channel": "sms"},
                )
            if response.status_code in (200, 201):
                print(f"[SMS SEND SUCCESS] Twilio Verify OTP dispatched successfully to {normalized_to}")
                logger.info("[SMS SEND SUCCESS] Twilio Verify OTP dispatched successfully to %s", normalized_to)
                return True
            else:
                try:
                    res_json = response.json()
                    error_detail = res_json.get("message", response.text)
                    error_code = res_json.get("code", response.status_code)
                except Exception:
                    error_detail = response.text
                    error_code = response.status_code
                err_msg = f"Twilio Verify delivery failed (Code {error_code}): {error_detail}"
                print(f"[SMS SEND FAILURE] {err_msg}")
                raise SMSDeliveryError(err_msg)
        except httpx.RequestError as req_err:
            err_msg = f"Network connection error contacting Twilio Verify: {req_err}"
            print(f"[SMS SEND FAILURE] {err_msg}")
            raise SMSDeliveryError(err_msg) from req_err

    # Option B: Twilio Standard SMS Messaging API
    url = f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}/Messages.json"
    normalized_from = normalize_phone_number(from_phone)

    try:
        print(f"[SMS] Sending message from {normalized_from} to {normalized_to} via Twilio...")
        with httpx.Client(timeout=15.0) as client:
            response = client.post(
                url,
                auth=(account_sid, auth_token),
                data={
                    "To": normalized_to,
                    "From": normalized_from,
                    "Body": message,
                },
            )

        if response.status_code in (200, 201):
            print(f"[SMS SEND SUCCESS] Verification SMS dispatched successfully to {normalized_to}")
            logger.info("[SMS SEND SUCCESS] Verification SMS dispatched successfully to %s", normalized_to)
            return True
        else:
            try:
                res_json = response.json()
                error_detail = res_json.get("message", response.text)
                error_code = res_json.get("code", response.status_code)
            except Exception:
                error_detail = response.text
                error_code = response.status_code

            err_msg = f"Twilio SMS delivery failed (Code {error_code}): {error_detail}"
            print(f"[SMS SEND FAILURE] {err_msg}")
            logger.error("[SMS SEND FAILURE] %s", err_msg)
            raise SMSDeliveryError(err_msg)

    except httpx.RequestError as req_err:
        err_msg = f"Network connection error while contacting Twilio: {req_err}"
        print(f"[SMS SEND FAILURE] {err_msg}")
        logger.error("[SMS SEND FAILURE] %s", req_err)
        raise SMSDeliveryError(err_msg) from req_err

    except SMSDeliveryError:
        raise

    except Exception as exc:
        err_msg = f"Unexpected error during SMS dispatch: {exc}"
        print(f"[SMS SEND FAILURE] {err_msg}")
        logger.error("[SMS SEND FAILURE] %s", exc)
        raise SMSDeliveryError(err_msg) from exc


def check_twilio_verify_otp(to_phone: str, code: str) -> bool:
    """Check Twilio Verify code if TWILIO_VERIFY_SERVICE_SID is configured."""
    account_sid = settings.TWILIO_ACCOUNT_SID.strip()
    auth_token = settings.TWILIO_AUTH_TOKEN.strip()
    verify_sid = settings.TWILIO_VERIFY_SERVICE_SID.strip()

    if not verify_sid or not account_sid or not auth_token:
        return False

    normalized_to = normalize_phone_number(to_phone)
    url = f"https://verify.twilio.com/v2/Services/{verify_sid}/VerificationCheck"

    try:
        with httpx.Client(timeout=15.0) as client:
            response = client.post(
                url,
                auth=(account_sid, auth_token),
                data={"To": normalized_to, "Code": code.strip()},
            )
        if response.status_code == 200:
            res_json = response.json()
            status_str = res_json.get("status", "")
            return status_str.lower() == "approved"
        return False
    except Exception as exc:
        logger.warning("Twilio VerifyCheck error: %s", exc)
        return False


def send_registration_otp_sms(to_phone: str, otp_code: str) -> bool:
    """Send 6-digit SMS verification code for new user registration."""
    message = f"EyeSpeak AI verification code: {otp_code}. This code expires in 5 minutes."
    return dispatch_twilio_sms(to_phone, message)


def send_password_reset_otp_sms(to_phone: str, otp_code: str) -> bool:
    """Send 6-digit SMS password reset verification code."""
    message = f"EyeSpeak AI Password Reset code: {otp_code}. This code expires in 5 minutes."
    return dispatch_twilio_sms(to_phone, message)


def send_test_sms(to_phone: str) -> bool:
    """Send diagnostic test SMS to verify Twilio configuration."""
    message = "EyeSpeak AI Test SMS: Your Twilio SMS integration is configured and operating successfully."
    return dispatch_twilio_sms(to_phone, message)

