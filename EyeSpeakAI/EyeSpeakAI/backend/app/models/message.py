"""SQLAlchemy model for Confirmed Patient Messages."""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.patient import Patient
    from app.models.session import Session


class CommunicationMessage(Base, TimestampMixin):
    """Historical archive of confirmed patient messages, category tags, and caregiver delivery status."""

    __tablename__ = "communication_messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("patients.id", ondelete="CASCADE"),
        nullable=False,
    )
    session_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("sessions.id", ondelete="SET NULL"),
        nullable=True,
    )

    raw_text: Mapped[str] = mapped_column(String(255), nullable=False)
    spoken_text: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(40), default="NEEDS", nullable=False)
    trigger_type: Mapped[str] = mapped_column(String(40), default="dwell_blink", nullable=False)

    is_emergency: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_delivered_to_caregiver: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    delivered_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    spoken_by_tts: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    patient_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    patient_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    patient_code: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    # Relationships
    patient: Mapped["Patient"] = relationship(
        "Patient",
        back_populates="messages",
    )
    session: Mapped[Optional["Session"]] = relationship(
        "Session",
        back_populates="messages",
    )

    def __repr__(self) -> str:
        return f"<CommunicationMessage(id={self.id}, patient_id={self.patient_id}, text='{self.raw_text[:20]}...')>"
