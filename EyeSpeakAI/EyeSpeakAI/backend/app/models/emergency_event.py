"""SQLAlchemy model for Explicit Patient Emergency Events and Caregiver Response."""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.caregiver import Caregiver
    from app.models.patient import Patient


class EmergencyEvent(Base, TimestampMixin):
    """Record of explicit patient emergency communication events and caregiver acknowledgement times."""

    __tablename__ = "emergency_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    alert_code: Mapped[str] = mapped_column(String(60), unique=True, index=True, nullable=False)
    patient_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("patients.id", ondelete="CASCADE"),
        nullable=False,
    )
    caregiver_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("caregivers.id", ondelete="SET NULL"),
        nullable=True,
    )

    emergency_type: Mapped[str] = mapped_column(String(40), default="EMERGENCY", nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    gaze_confidence: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    blink_confidence: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    acknowledged: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    acknowledged_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    response_time_seconds: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    disclaimer: Mapped[str] = mapped_column(
        Text,
        default="Explicit patient communication event only. Not an automated medical diagnostic alert.",
        nullable=False,
    )

    # Relationships
    patient: Mapped["Patient"] = relationship(
        "Patient",
        back_populates="emergency_events",
    )
    caregiver: Mapped[Optional["Caregiver"]] = relationship(
        "Caregiver",
        back_populates="acknowledged_emergencies",
    )

    def __repr__(self) -> str:
        return f"<EmergencyEvent(code='{self.alert_code}', type='{self.emergency_type}', ack={self.acknowledged})>"
