"""Repository for Email OTP Verification & Rate Limiting."""

from datetime import datetime, timedelta, timezone
import json
import secrets
from typing import Any, Dict, Optional
from sqlalchemy.orm import Session

from app.db.repositories.base import BaseRepository
from app.models.email_otp import EmailOtp


def generate_6digit_otp() -> str:
    """Generate a cryptographically secure 6-digit random verification code."""
    return f"{secrets.randbelow(900000) + 100000}"


class OtpRepository(BaseRepository[EmailOtp]):
    """Data access layer for 6-digit OTP verification across Email and SMS channels."""

    def __init__(self):
        super().__init__(EmailOtp)

    def create_otp(
        self,
        db: Session,
        identifier: str,
        purpose: str,
        channel: str = "EMAIL",
        payload_data: Optional[Dict[str, Any]] = None,
        expires_in_minutes: int = 5,
    ) -> EmailOtp:
        """Invalidate previous pending OTPs and generate a fresh 6-digit OTP for Email or SMS."""
        ident_clean = identifier.strip().lower() if "@" in identifier else identifier.strip()
        purpose_clean = purpose.strip().upper()
        channel_clean = channel.strip().upper() if channel else ("EMAIL" if "@" in identifier else "SMS")
        now = datetime.now(timezone.utc)

        # Invalidate existing unconsumed OTPs for this identifier/email/phone and purpose
        db.query(EmailOtp).filter(
            (EmailOtp.identifier == ident_clean) | (EmailOtp.email == ident_clean) | (EmailOtp.phone == ident_clean),
            EmailOtp.purpose == purpose_clean,
            EmailOtp.is_consumed == False,
        ).update({"is_consumed": True}, synchronize_session=False)

        otp_code = generate_6digit_otp()
        payload_json = json.dumps(payload_data) if payload_data else None

        email_val = ident_clean if ("@" in ident_clean or channel_clean == "EMAIL") else (payload_data.get("email") if payload_data else None)
        phone_val = ident_clean if ("@" not in ident_clean and channel_clean == "SMS") else (payload_data.get("phone") if payload_data else None)

        otp_record = EmailOtp(
            identifier=ident_clean,
            email=email_val,
            phone=phone_val,
            channel=channel_clean,
            otp_code=otp_code,
            purpose=purpose_clean,
            payload=payload_json,
            attempts=0,
            expires_at=now + timedelta(minutes=expires_in_minutes),
            last_sent_at=now,
            is_consumed=False,
        )
        db.add(otp_record)
        db.commit()
        db.refresh(otp_record)
        return otp_record

    def get_active_otp(
        self, db: Session, identifier: str, purpose: str, channel: Optional[str] = None
    ) -> Optional[EmailOtp]:
        """Retrieve the current active unconsumed OTP for the given identifier (email or phone) and purpose."""
        ident_clean = identifier.strip().lower() if "@" in identifier else identifier.strip()
        purpose_clean = purpose.strip().upper()
        query = db.query(EmailOtp).filter(
            (EmailOtp.identifier == ident_clean) | (EmailOtp.email == ident_clean) | (EmailOtp.phone == ident_clean),
            EmailOtp.purpose == purpose_clean,
            EmailOtp.is_consumed == False,
        )
        if channel:
            query = query.filter(EmailOtp.channel == channel.strip().upper())
        return query.order_by(EmailOtp.id.desc()).first()

    def get_latest_otp(
        self, db: Session, identifier: str, purpose: str, channel: Optional[str] = None
    ) -> Optional[EmailOtp]:
        """Retrieve the most recently generated OTP for the given identifier and purpose (consumed or not)."""
        ident_clean = identifier.strip().lower() if "@" in identifier else identifier.strip()
        purpose_clean = purpose.strip().upper()
        query = db.query(EmailOtp).filter(
            (EmailOtp.identifier == ident_clean) | (EmailOtp.email == ident_clean) | (EmailOtp.phone == ident_clean),
            EmailOtp.purpose == purpose_clean,
        )
        if channel:
            query = query.filter(EmailOtp.channel == channel.strip().upper())
        return query.order_by(EmailOtp.id.desc()).first()

    def is_previous_otp(
        self, db: Session, identifier: str, purpose: str, otp_code: str, latest_id: Optional[int] = None
    ) -> bool:
        """Check if an entered OTP code matches any previous OTP generated for this user that is no longer the latest active."""
        ident_clean = identifier.strip().lower() if "@" in identifier else identifier.strip()
        purpose_clean = purpose.strip().upper()
        code_clean = otp_code.strip()
        query = db.query(EmailOtp).filter(
            (EmailOtp.identifier == ident_clean) | (EmailOtp.email == ident_clean) | (EmailOtp.phone == ident_clean),
            EmailOtp.purpose == purpose_clean,
            EmailOtp.otp_code == code_clean,
        )
        if latest_id is not None:
            query = query.filter(EmailOtp.id < latest_id)
        else:
            query = query.filter(EmailOtp.is_consumed == True)
        return query.first() is not None

    def get_by_reset_token(self, db: Session, reset_token: str) -> Optional[EmailOtp]:
        """Retrieve OTP record matching password reset session token."""
        if not reset_token or not reset_token.strip():
            return None
        return (
            db.query(EmailOtp)
            .filter(
                EmailOtp.reset_token == reset_token.strip(),
                EmailOtp.purpose == "PASSWORD_RESET",
            )
            .first()
        )

    def increment_attempts(self, db: Session, otp: EmailOtp) -> int:
        """Increment failed verification attempts."""
        otp.attempts += 1
        db.commit()
        db.refresh(otp)
        return otp.attempts

    def consume_otp(self, db: Session, otp: EmailOtp) -> None:
        """Mark OTP as consumed (single-use)."""
        otp.is_consumed = True
        db.commit()
        db.refresh(otp)

    def set_reset_session_token(self, db: Session, otp: EmailOtp, token: str) -> None:
        """Store verified reset session token on the OTP record."""
        otp.reset_token = token
        db.commit()
        db.refresh(otp)


otp_repo = OtpRepository()
