"""Configuration parameters for the 9-point gaze calibration engine."""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Tuple


@dataclass
class TargetPointConfig:
    """Normalized screen coordinates (x, y) for a calibration target."""

    index: int
    name: str
    target_x: float
    target_y: float


def get_default_9_points() -> List[TargetPointConfig]:
    """Standard 9-point grid layout covering the screen perimeter and center."""
    return [
        TargetPointConfig(index=0, name="Top-Left", target_x=0.15, target_y=0.15),
        TargetPointConfig(index=1, name="Top-Center", target_x=0.50, target_y=0.15),
        TargetPointConfig(index=2, name="Top-Right", target_x=0.85, target_y=0.15),
        TargetPointConfig(index=3, name="Middle-Left", target_x=0.15, target_y=0.50),
        TargetPointConfig(index=4, name="Center", target_x=0.50, target_y=0.50),
        TargetPointConfig(index=5, name="Middle-Right", target_x=0.85, target_y=0.50),
        TargetPointConfig(index=6, name="Bottom-Left", target_x=0.15, target_y=0.85),
        TargetPointConfig(index=7, name="Bottom-Center", target_x=0.50, target_y=0.85),
        TargetPointConfig(index=8, name="Bottom-Right", target_x=0.85, target_y=0.85),
    ]


@dataclass
class CalibrationConfig:
    """Settings controlling calibration timing, sample thresholds, and storage."""

    # Target Points
    targets: List[TargetPointConfig] = field(default_factory=get_default_9_points)

    # Timing Windows (Seconds)
    lead_in_delay_s: float = 0.50          # Saccade lead-in before sample recording starts
    target_fixation_duration_s: float = 1.40 # Target fixation sample collection time
    transition_delay_s: float = 0.40       # Pause between successive targets

    # Sample Collection & Outlier Rejection
    min_valid_samples_per_point: int = 20  # Minimum clean samples needed per point
    max_iris_variance: float = 0.08        # Maximum allowed standard deviation for fixation stability
    ear_closed_threshold: float = 0.20     # Discard samples with closed/blinking eyes

    # Storage Paths
    storage_dir: str = str(Path(__file__).resolve().parent.parent.parent / "data" / "calibration")
    default_profile_name: str = "patient_default.json"
