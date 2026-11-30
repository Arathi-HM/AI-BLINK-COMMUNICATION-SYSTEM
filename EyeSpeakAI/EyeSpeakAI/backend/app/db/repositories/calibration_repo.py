"""Repository for Gaze Calibration Profiles."""

from typing import List, Optional
from sqlalchemy.orm import Session

from app.db.repositories.base import BaseRepository
from app.models.calibration import Calibration


class CalibrationRepository(BaseRepository[Calibration]):
    """Data access layer for Calibration profiles."""

    def __init__(self):
        super().__init__(Calibration)

    def get_by_code(self, db: Session, calibration_code: str) -> Optional[Calibration]:
        """Retrieve calibration record by code."""
        return db.query(Calibration).filter(Calibration.calibration_code == calibration_code).first()

    def get_active_profile(self, db: Session, patient_id: int) -> Optional[Calibration]:
        """Retrieve most recent active calibration profile for patient."""
        return (
            db.query(Calibration)
            .filter(Calibration.patient_id == patient_id, Calibration.is_active == True)
            .order_by(Calibration.id.desc())
            .first()
        )

    def store_calibration(
        self,
        db: Session,
        patient_id: int,
        calibration_code: str,
        rmse_error: float,
        quality_grade: str,
        mapping_coefficients_json: str,
        grid_points_count: int = 9,
        model_type: str = "polynomial",
    ) -> Calibration:
        """Save a new calibration profile and mark as active."""
        # Deactivate previous profiles
        db.query(Calibration).filter(Calibration.patient_id == patient_id).update({"is_active": False})

        cal = Calibration(
            patient_id=patient_id,
            calibration_code=calibration_code,
            rmse_error=rmse_error,
            quality_grade=quality_grade,
            mapping_coefficients_json=mapping_coefficients_json,
            grid_points_count=grid_points_count,
            model_type=model_type,
            is_active=True,
        )
        return self.create(db, cal)


calibration_repo = CalibrationRepository()
