"""SQLAlchemy model for Patient Tracking & Communication Sessions."""

from datetime import datetime, timezone
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.blink_event import BlinkEvent
    from app.models.gaze_event import GazeEvent
    from app.models.message import CommunicationMessage
    from app.models.patient import Patient


class Session(Base, TimestampMixin):
    """Communication session tracking duration, interactions, blinks, and selections."""

    __tablename__ = "sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_uuid: Mapped[str] = mapped_column(String(60), unique=True, index=True, nullable=False)
    patient_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("patients.id", ondelete="CASCADE"),
        nullable=False,
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_seconds: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    total_selections: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_blinks: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_emergencies: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    patient: Mapped["Patient"] = relationship(
        "Patient",
        back_populates="sessions",
    )
    blink_events: Mapped[List["BlinkEvent"]] = relationship(
        "BlinkEvent",
        back_populates="session",
        cascade="all, delete-orphan",
    )
    gaze_events: Mapped[List["GazeEvent"]] = relationship(
        "GazeEvent",
        back_populates="session",
        cascade="all, delete-orphan",
    )
    messages: Mapped[List["CommunicationMessage"]] = relationship(
        "CommunicationMessage",
        back_populates="session",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Session(uuid='{self.session_uuid}', patient_id={self.patient_id}, selections={self.total_selections})>"
