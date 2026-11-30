"""SQLAlchemy model for Assistive Communication Usage Analytics."""

from typing import TYPE_CHECKING, Optional

from sqlalchemy import Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.patient import Patient


class Analytics(Base, TimestampMixin):
    """Daily or periodic aggregated communication analytics and assistive performance metrics."""

    __tablename__ = "analytics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("patients.id", ondelete="CASCADE"),
        nullable=False,
    )

    date: Mapped[str] = mapped_column(String(20), index=True, nullable=False)  # YYYY-MM-DD
    total_sessions_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_active_seconds: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    total_messages_composed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_intentional_blinks: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_emergencies_triggered: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    average_gaze_confidence: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    average_response_time_seconds: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    top_categories_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationship
    patient: Mapped["Patient"] = relationship(
        "Patient",
        back_populates="analytics",
    )

    def __repr__(self) -> str:
        return f"<Analytics(patient_id={self.patient_id}, date='{self.date}', messages={self.total_messages_composed})>"
