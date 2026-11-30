"""SQLAlchemy Model for Secure Email OTP Verification & Recovery."""

from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin


class EmailOtp(Base, TimestampMixin):
    """Stores temporary 6-digit OTP codes for Registration and Password Reset via Email or SMS."""

    __tablename__ = "email_otps"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    identifier: Mapped[Optional[str]] = mapped_column(String(255), index=True, nullable=True)  # Normalized email or phone
    email: Mapped[Optional[str]] = mapped_column(String(255), index=True, nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(50), index=True, nullable=True)
    channel: Mapped[str] = mapped_column(String(20), default="EMAIL", nullable=False)  # "EMAIL" | "SMS"
    otp_code: Mapped[str] = mapped_column(String(6), nullable=False)
    purpose: Mapped[str] = mapped_column(String(30), nullable=False)  # "REGISTRATION" | "PASSWORD_RESET"
    payload: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON-encoded pending user info
    attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    last_sent_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    is_consumed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    reset_token: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
