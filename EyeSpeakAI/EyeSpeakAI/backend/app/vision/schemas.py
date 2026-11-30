"""Data schemas and representations for facial, ocular, and iris landmarks."""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple


@dataclass
class LandmarkPoint:
    """Represents a normalized 3D landmark coordinate [0.0, 1.0]."""

    x: float
    y: float
    z: float = 0.0
    visibility: float = 1.0
    presence: float = 1.0

    def to_pixel(self, image_width: int, image_height: int) -> Tuple[int, int]:
        """Convert normalized (x, y) coordinates to pixel space (px_x, px_y)."""
        px_x = int(round(self.x * image_width))
        px_y = int(round(self.y * image_height))
        # Clamp within frame bounds
        px_x = max(0, min(image_width - 1, px_x))
        px_y = max(0, min(image_height - 1, px_y))
        return px_x, px_y


@dataclass
class EyeLandmarks:
    """Extracted landmarks and bounding region for an individual eye."""

    contour_landmarks: List[LandmarkPoint]
    inner_canthus: LandmarkPoint   # Inner corner
    outer_canthus: LandmarkPoint   # Outer corner
    top_eyelid: LandmarkPoint      # Upper center lid point
    bottom_eyelid: LandmarkPoint   # Lower center lid point
    bounding_box_px: Tuple[int, int, int, int]  # (x_min, y_min, x_max, y_max)
    key_ear_landmarks: List[LandmarkPoint] = field(default_factory=list)


@dataclass
class IrisLandmarks:
    """Extracted iris center and boundary landmarks."""

    center: LandmarkPoint
    boundary_landmarks: List[LandmarkPoint]
    center_px: Tuple[int, int]
    radius_px: float


@dataclass
class FaceLandmarksResult:
    """Complete structured detection result for a single processed video frame."""

    face_detected: bool
    confidence: float = 0.0
    all_landmarks: List[LandmarkPoint] = field(default_factory=list)
    left_eye: Optional[EyeLandmarks] = None
    right_eye: Optional[EyeLandmarks] = None
    left_iris: Optional[IrisLandmarks] = None
    right_iris: Optional[IrisLandmarks] = None
    face_bounding_box_px: Optional[Tuple[int, int, int, int]] = None
    processing_time_ms: float = 0.0
    error_message: Optional[str] = None
