"""Data schemas for gaze feature vectors, calibration profiles, and estimation results."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional
import numpy as np


class CalibrationState(str, Enum):
    """Lifecycle states of the calibration engine."""

    IDLE = "idle"
    COUNTDOWN = "countdown"
    LEAD_IN = "lead_in"              # Target visible, allowing patient saccade
    FIXATING = "fixating"            # Actively recording stable samples
    POINT_SUCCESS = "point_success"  # Target captured, short transition pause
    COMPLETED = "completed"          # All 9 points gathered and fitted
    CANCELLED = "cancelled"


@dataclass
class GazeFeatureVector:
    """Normalized ocular and facial geometry extracted from a single video frame."""

    left_iris_x: float
    left_iris_y: float
    right_iris_x: float
    right_iris_y: float
    combined_iris_x: float
    combined_iris_y: float
    head_dx: float = 0.0
    head_dy: float = 0.0
    ear: float = 0.30
    timestamp: float = 0.0
    is_valid: bool = True

    def to_feature_array(self) -> np.ndarray:
        """Convert into a 2nd-order polynomial basis feature vector.

        Basis: [1, Rx, Ry, Rx^2, Ry^2, Rx * Ry, Hx, Hy]
        """
        rx = self.combined_iris_x
        ry = self.combined_iris_y
        hx = self.head_dx
        hy = self.head_dy
        return np.array([1.0, rx, ry, rx**2, ry**2, rx * ry, hx, hy], dtype=np.float64)


@dataclass
class TargetCalibrationData:
    """Aggregated stable calibration features for a single target point."""

    target_index: int
    target_name: str
    target_screen_x: float
    target_screen_y: float
    mean_features: List[float]
    sample_count: int
    std_deviation: float
    is_stable: bool


@dataclass
class CalibrationQuality:
    """Accuracy metrics and quality rating for a fitted calibration."""

    rmse: float                     # Root Mean Square Error in normalized coordinates
    mean_error_radius: float        # Mean Euclidean distance from target to prediction
    max_error_radius: float         # Worst-case single point error
    grade: str                      # EXCELLENT, GOOD, FAIR, POOR
    per_point_errors: List[float] = field(default_factory=list)


@dataclass
class CalibrationProfile:
    """Complete serialized calibration model and telemetry."""

    profile_id: str
    patient_id: str
    created_at: str
    model_type: str                 # "polynomial_v1"
    weights_x: List[float]
    weights_y: List[float]
    quality: CalibrationQuality
    points_data: List[TargetCalibrationData]

    def to_dict(self) -> Dict[str, Any]:
        """Serialize profile to JSON-compatible dictionary."""
        return {
            "profile_id": self.profile_id,
            "patient_id": self.patient_id,
            "created_at": self.created_at,
            "model_type": self.model_type,
            "weights_x": self.weights_x,
            "weights_y": self.weights_y,
            "quality": {
                "rmse": self.quality.rmse,
                "mean_error_radius": self.quality.mean_error_radius,
                "max_error_radius": self.quality.max_error_radius,
                "grade": self.quality.grade,
                "per_point_errors": self.quality.per_point_errors,
            },
            "points_data": [
                {
                    "target_index": p.target_index,
                    "target_name": p.target_name,
                    "target_screen_x": p.target_screen_x,
                    "target_screen_y": p.target_screen_y,
                    "mean_features": p.mean_features,
                    "sample_count": p.sample_count,
                    "std_deviation": p.std_deviation,
                    "is_stable": p.is_stable,
                }
                for p in self.points_data
            ],
        }


@dataclass
class GazeEstimationResult:
    """Estimated on-screen gaze point."""

    screen_x: float                 # Clamped [0.0, 1.0]
    screen_y: float                 # Clamped [0.0, 1.0]
    confidence: float = 0.0
    is_valid: bool = False
    raw_features: Optional[GazeFeatureVector] = None
