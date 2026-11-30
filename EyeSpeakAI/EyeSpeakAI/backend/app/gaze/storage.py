"""Calibration Storage: Saves, loads, and manages patient calibration JSON profiles."""

import json
import logging
import os
from pathlib import Path
from typing import List, Optional

from app.gaze.schemas import (
    CalibrationProfile,
    CalibrationQuality,
    TargetCalibrationData,
)

logger = logging.getLogger("eyespeak.gaze.storage")


class CalibrationStorage:
    """Manages file persistence of calibration profiles in JSON format."""

    def __init__(self, storage_dir: Optional[str] = None):
        if storage_dir is None:
            self.storage_dir = Path(__file__).resolve().parent.parent.parent / "data" / "calibration"
        else:
            self.storage_dir = Path(storage_dir)

        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def save_profile(self, profile: CalibrationProfile, filename: Optional[str] = None) -> str:
        """Save a CalibrationProfile to a JSON file.

        Returns:
            Path string to the saved JSON file.
        """
        if filename is None:
            safe_id = profile.profile_id.replace(" ", "_").lower()
            filename = f"calibration_{safe_id}.json"

        if not filename.endswith(".json"):
            filename += ".json"

        target_path = self.storage_dir / filename
        data = profile.to_dict()

        with open(target_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

        logger.info("Saved calibration profile [%s] to %s", profile.profile_id, target_path)
        return str(target_path)

    def load_profile(self, filename: str) -> Optional[CalibrationProfile]:
        """Load a CalibrationProfile from a JSON file."""
        if not filename.endswith(".json"):
            filename += ".json"

        target_path = self.storage_dir / filename
        if not target_path.exists():
            logger.warning("Calibration file not found at: %s", target_path)
            return None

        try:
            with open(target_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            quality = CalibrationQuality(
                rmse=data["quality"]["rmse"],
                mean_error_radius=data["quality"]["mean_error_radius"],
                max_error_radius=data["quality"]["max_error_radius"],
                grade=data["quality"]["grade"],
                per_point_errors=data["quality"].get("per_point_errors", []),
            )

            points_data = [
                TargetCalibrationData(
                    target_index=p["target_index"],
                    target_name=p["target_name"],
                    target_screen_x=p["target_screen_x"],
                    target_screen_y=p["target_screen_y"],
                    mean_features=p["mean_features"],
                    sample_count=p["sample_count"],
                    std_deviation=p["std_deviation"],
                    is_stable=p["is_stable"],
                )
                for p in data.get("points_data", [])
            ]

            profile = CalibrationProfile(
                profile_id=data["profile_id"],
                patient_id=data.get("patient_id", "default_patient"),
                created_at=data["created_at"],
                model_type=data.get("model_type", "polynomial_v1"),
                weights_x=data["weights_x"],
                weights_y=data["weights_y"],
                quality=quality,
                points_data=points_data,
            )

            logger.info("Loaded calibration profile [%s] (Grade: %s, RMSE: %.4f)", profile.profile_id, quality.grade, quality.rmse)
            return profile

        except Exception as e:
            logger.error("Failed to parse calibration profile %s: %s", target_path, e, exc_info=True)
            return None

    def list_profiles(self) -> List[str]:
        """List all available calibration JSON profile filenames."""
        return [f.name for f in self.storage_dir.glob("*.json")]
