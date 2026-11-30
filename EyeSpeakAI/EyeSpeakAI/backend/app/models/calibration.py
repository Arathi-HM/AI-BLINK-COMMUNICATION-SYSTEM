"""SQLAlchemy model for Gaze Calibration Profiles."""

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.patient import Patient


class Calibration(Base, TimestampMixin):
    """Personalized 9-point gaze calibration profile and polynomial mapping coefficients."""

    __tablename__ = "calibrations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    calibration_code: Mapped[str] = mapped_column(String(60), unique=True, index=True, nullable=False)
    patient_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("patients.id", ondelete="CASCADE"),
        nullable=False,
    )

    grid_points_count: Mapped[int] = mapped_column(Integer, default=9, nullable=False)
    rmse_error: Mapped[float] = mapped_column(Float, nullable=False)
    quality_grade: Mapped[str] = mapped_column(String(20), nullable=False)  # EXCELLENT, GOOD, FAIR, POOR
    model_type: Mapped[str] = mapped_column(String(30), default="polynomial", nullable=False)
    mapping_coefficients_json: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationship
    patient: Mapped["Patient"] = relationship(
        "Patient",
        back_populates="calibrations",
    )

    def __repr__(self) -> str:
        return f"<Calibration(code='{self.calibration_code}', grade='{self.quality_grade}', rmse={self.rmse_error:.4f})>"
