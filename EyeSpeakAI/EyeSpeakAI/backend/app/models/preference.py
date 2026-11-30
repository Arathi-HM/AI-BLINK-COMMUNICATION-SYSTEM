"""SQLAlchemy model for Patient Preferences and Assistive Configuration."""

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.patient import Patient


class PatientPreference(Base, TimestampMixin):
    """Personalized assistive timing, gaze thresholds, and visual UI preferences for a patient."""

    __tablename__ = "patient_preferences"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("patients.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )

    # Assistive Timings & Gaze Parameters
    dwell_time_ms: Mapped[int] = mapped_column(Integer, default=1200, nullable=False)
    blink_min_duration_ms: Mapped[int] = mapped_column(Integer, default=220, nullable=False)
    blink_max_duration_ms: Mapped[int] = mapped_column(Integer, default=850, nullable=False)
    ear_threshold: Mapped[float] = mapped_column(Float, default=0.21, nullable=False)
    min_confidence: Mapped[float] = mapped_column(Float, default=0.60, nullable=False)

    # Visual UI & Accessibility Options
    high_contrast_theme: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    sound_chimes_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    cursor_smoothing_factor: Mapped[float] = mapped_column(Float, default=0.85, nullable=False)

    # Voice & Speech Options
    tts_voice_rate: Mapped[int] = mapped_column(Integer, default=165, nullable=False)
    tts_volume: Mapped[float] = mapped_column(Float, default=0.95, nullable=False)
    tts_voice_id: Mapped[str] = mapped_column(String(50), default="default", nullable=False)
    preferred_category: Mapped[str] = mapped_column(String(30), default="NEEDS", nullable=False)

    # Relationship
    patient: Mapped["Patient"] = relationship(
        "Patient",
        back_populates="preferences",
    )

    def __repr__(self) -> str:
        return f"<PatientPreference(patient_id={self.patient_id}, dwell={self.dwell_time_ms}ms)>"
