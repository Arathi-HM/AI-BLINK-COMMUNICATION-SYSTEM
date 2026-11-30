"""SQLAlchemy model for Patients."""

from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.analytics import Analytics
    from app.models.calibration import Calibration
    from app.models.caregiver import Caregiver
    from app.models.emergency_event import EmergencyEvent
    from app.models.message import CommunicationMessage
    from app.models.preference import PatientPreference
    from app.models.session import Session


class Patient(Base, TimestampMixin):
    """Locked-in or speech-impaired patient profile using EyeSpeakAI."""

    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    age: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    gender: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    room_number: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    caregiver_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("caregivers.id", ondelete="SET NULL"),
        nullable=True,
    )

    # Relationships
    caregiver: Mapped[Optional["Caregiver"]] = relationship(
        "Caregiver",
        back_populates="patients",
    )
    preferences: Mapped[Optional["PatientPreference"]] = relationship(
        "PatientPreference",
        uselist=False,
        back_populates="patient",
        cascade="all, delete-orphan",
    )
    calibrations: Mapped[List["Calibration"]] = relationship(
        "Calibration",
        back_populates="patient",
        cascade="all, delete-orphan",
    )
    sessions: Mapped[List["Session"]] = relationship(
        "Session",
        back_populates="patient",
        cascade="all, delete-orphan",
    )
    messages: Mapped[List["CommunicationMessage"]] = relationship(
        "CommunicationMessage",
        back_populates="patient",
        cascade="all, delete-orphan",
    )
    emergency_events: Mapped[List["EmergencyEvent"]] = relationship(
        "EmergencyEvent",
        back_populates="patient",
        cascade="all, delete-orphan",
    )
    analytics: Mapped[List["Analytics"]] = relationship(
        "Analytics",
        back_populates="patient",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Patient(id={self.id}, code='{self.patient_code}', name='{self.name}')>"
