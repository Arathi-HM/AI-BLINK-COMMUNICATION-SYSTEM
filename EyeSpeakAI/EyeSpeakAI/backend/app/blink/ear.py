"""Eye Aspect Ratio (EAR) and eye openness geometric computation."""

import math
from typing import Optional, Tuple

from app.vision.schemas import EyeLandmarks, LandmarkPoint


def pixel_distance(p1: LandmarkPoint, p2: LandmarkPoint, width: int, height: int) -> float:
    """Calculate Euclidean distance between two landmark points in pixel space."""
    x1, y1 = p1.to_pixel(width, height)
    x2, y2 = p2.to_pixel(width, height)
    return math.hypot(x1 - x2, y1 - y2)


def compute_eye_aspect_ratio(
    eye: Optional[EyeLandmarks], image_width: int = 1280, image_height: int = 720
) -> float:
    """Compute Eye Aspect Ratio (EAR) from eye landmarks in pixel space.

    Formula:
        EAR = (||p2 - p6|| + ||p3 - p5||) / (2 * ||p1 - p4||)

    where:
        p1, p4 are the outer and inner canthi (horizontal span)
        p2, p6 and p3, p5 are vertical eyelid pairs

    Args:
        eye: EyeLandmarks containing contour and key points.
        image_width: Video frame pixel width.
        image_height: Video frame pixel height.

    Returns:
        float: EAR value (typically ~0.26-0.38 for open eyes, < 0.19 for closed eyes).
    """
    if eye is None or not eye.contour_landmarks:
        return 0.0

    # If 6-point EAR landmarks are available, use standard 6-point EAR
    if eye.key_ear_landmarks and len(eye.key_ear_landmarks) >= 6:
        p1 = eye.key_ear_landmarks[0]  # Outer canthus
        p2 = eye.key_ear_landmarks[1]  # Top 1
        p3 = eye.key_ear_landmarks[2]  # Top 2
        p4 = eye.key_ear_landmarks[3]  # Inner canthus
        p5 = eye.key_ear_landmarks[4]  # Bottom 2
        p6 = eye.key_ear_landmarks[5]  # Bottom 1

        v1 = pixel_distance(p2, p6, image_width, image_height)
        v2 = pixel_distance(p3, p5, image_width, image_height)
        h = pixel_distance(p1, p4, image_width, image_height)

        if h < 1.0:
            return 0.0

        ear = (v1 + v2) / (2.0 * h)
        return round(ear, 4)

    # Fallback to direct top/bottom and inner/outer canthi
    v = pixel_distance(eye.top_eyelid, eye.bottom_eyelid, image_width, image_height)
    h = pixel_distance(eye.inner_canthus, eye.outer_canthus, image_width, image_height)

    if h < 1.0:
        return 0.0

    return round(v / h, 4)


def compute_eye_openness_metrics(
    left_eye: Optional[EyeLandmarks],
    right_eye: Optional[EyeLandmarks],
    image_width: int = 1280,
    image_height: int = 720,
) -> Tuple[float, float, float]:
    """Compute left, right, and combined EAR metrics.

    Returns:
        Tuple[float, float, float]: (left_ear, right_ear, combined_ear)
    """
    left_ear = compute_eye_aspect_ratio(left_eye, image_width, image_height)
    right_ear = compute_eye_aspect_ratio(right_eye, image_width, image_height)

    if left_ear > 0.0 and right_ear > 0.0:
        combined_ear = (left_ear + right_ear) / 2.0
    elif left_ear > 0.0:
        combined_ear = left_ear
    elif right_ear > 0.0:
        combined_ear = right_ear
    else:
        combined_ear = 0.0

    return left_ear, right_ear, round(combined_ear, 4)
