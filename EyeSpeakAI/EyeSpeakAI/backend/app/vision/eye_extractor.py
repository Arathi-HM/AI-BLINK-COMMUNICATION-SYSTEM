"""Eye and Iris Landmark Extractor."""

import math
from typing import List, Optional, Tuple

from app.vision.schemas import EyeLandmarks, IrisLandmarks, LandmarkPoint


class EyeLandmarkIndices:
    """Canonical MediaPipe 478-landmark indices for eye and iris regions."""

    # Left Eye (Patient's Right, Viewer's Left in mirror view)
    # Contour points in clockwise order
    LEFT_EYE_CONTOUR = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
    LEFT_EYE_INNER = 133
    LEFT_EYE_OUTER = 33
    LEFT_EYE_TOP = 159
    LEFT_EYE_BOTTOM = 145
    LEFT_EYE_EAR_POINTS = [33, 160, 158, 133, 153, 144]

    # Right Eye (Patient's Left, Viewer's Right in mirror view)
    # Contour points in clockwise order
    RIGHT_EYE_CONTOUR = [263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386, 387, 388, 466]
    RIGHT_EYE_INNER = 362
    RIGHT_EYE_OUTER = 263
    RIGHT_EYE_TOP = 386
    RIGHT_EYE_BOTTOM = 374
    RIGHT_EYE_EAR_POINTS = [362, 385, 387, 263, 373, 380]

    # Iris landmarks (available in 478-landmark model)
    LEFT_IRIS_CENTER = 468
    LEFT_IRIS_RING = [469, 470, 471, 472]

    RIGHT_IRIS_CENTER = 473
    RIGHT_IRIS_RING = [474, 475, 476, 477]


class EyeLandmarkExtractor:
    """Extracts granular eye contours, eyelid landmarks, and iris geometry from face mesh."""

    @staticmethod
    def extract_left_eye(
        landmarks: List[LandmarkPoint], image_width: int, image_height: int
    ) -> Optional[EyeLandmarks]:
        """Extract Left Eye landmarks and bounding box."""
        if not landmarks or len(landmarks) < 468:
            return None

        contour = [landmarks[idx] for idx in EyeLandmarkIndices.LEFT_EYE_CONTOUR if idx < len(landmarks)]
        inner = landmarks[EyeLandmarkIndices.LEFT_EYE_INNER]
        outer = landmarks[EyeLandmarkIndices.LEFT_EYE_OUTER]
        top = landmarks[EyeLandmarkIndices.LEFT_EYE_TOP]
        bottom = landmarks[EyeLandmarkIndices.LEFT_EYE_BOTTOM]
        ear_pts = [landmarks[idx] for idx in EyeLandmarkIndices.LEFT_EYE_EAR_POINTS if idx < len(landmarks)]

        bbox = EyeLandmarkExtractor._compute_bounding_box(contour, image_width, image_height, padding=0.25)

        return EyeLandmarks(
            contour_landmarks=contour,
            inner_canthus=inner,
            outer_canthus=outer,
            top_eyelid=top,
            bottom_eyelid=bottom,
            bounding_box_px=bbox,
            key_ear_landmarks=ear_pts,
        )

    @staticmethod
    def extract_right_eye(
        landmarks: List[LandmarkPoint], image_width: int, image_height: int
    ) -> Optional[EyeLandmarks]:
        """Extract Right Eye landmarks and bounding box."""
        if not landmarks or len(landmarks) < 468:
            return None

        contour = [landmarks[idx] for idx in EyeLandmarkIndices.RIGHT_EYE_CONTOUR if idx < len(landmarks)]
        inner = landmarks[EyeLandmarkIndices.RIGHT_EYE_INNER]
        outer = landmarks[EyeLandmarkIndices.RIGHT_EYE_OUTER]
        top = landmarks[EyeLandmarkIndices.RIGHT_EYE_TOP]
        bottom = landmarks[EyeLandmarkIndices.RIGHT_EYE_BOTTOM]
        ear_pts = [landmarks[idx] for idx in EyeLandmarkIndices.RIGHT_EYE_EAR_POINTS if idx < len(landmarks)]

        bbox = EyeLandmarkExtractor._compute_bounding_box(contour, image_width, image_height, padding=0.25)

        return EyeLandmarks(
            contour_landmarks=contour,
            inner_canthus=inner,
            outer_canthus=outer,
            top_eyelid=top,
            bottom_eyelid=bottom,
            bounding_box_px=bbox,
            key_ear_landmarks=ear_pts,
        )

    @staticmethod
    def extract_left_iris(
        landmarks: List[LandmarkPoint], image_width: int, image_height: int
    ) -> Optional[IrisLandmarks]:
        """Extract Left Iris center and radius."""
        if not landmarks or len(landmarks) < 473:
            return None

        center_lm = landmarks[EyeLandmarkIndices.LEFT_IRIS_CENTER]
        ring_lms = [landmarks[idx] for idx in EyeLandmarkIndices.LEFT_IRIS_RING if idx < len(landmarks)]

        center_px = center_lm.to_pixel(image_width, image_height)

        # Calculate iris radius in pixels
        radius_px = 0.0
        if ring_lms:
            distances = [
                math.hypot(lm.to_pixel(image_width, image_height)[0] - center_px[0],
                           lm.to_pixel(image_width, image_height)[1] - center_px[1])
                for lm in ring_lms
            ]
            radius_px = sum(distances) / len(distances) if distances else 4.0

        return IrisLandmarks(
            center=center_lm,
            boundary_landmarks=ring_lms,
            center_px=center_px,
            radius_px=max(2.0, radius_px),
        )

    @staticmethod
    def extract_right_iris(
        landmarks: List[LandmarkPoint], image_width: int, image_height: int
    ) -> Optional[IrisLandmarks]:
        """Extract Right Iris center and radius."""
        if not landmarks or len(landmarks) < 478:
            return None

        center_lm = landmarks[EyeLandmarkIndices.RIGHT_IRIS_CENTER]
        ring_lms = [landmarks[idx] for idx in EyeLandmarkIndices.RIGHT_IRIS_RING if idx < len(landmarks)]

        center_px = center_lm.to_pixel(image_width, image_height)

        # Calculate iris radius in pixels
        radius_px = 0.0
        if ring_lms:
            distances = [
                math.hypot(lm.to_pixel(image_width, image_height)[0] - center_px[0],
                           lm.to_pixel(image_width, image_height)[1] - center_px[1])
                for lm in ring_lms
            ]
            radius_px = sum(distances) / len(distances) if distances else 4.0

        return IrisLandmarks(
            center=center_lm,
            boundary_landmarks=ring_lms,
            center_px=center_px,
            radius_px=max(2.0, radius_px),
        )

    @staticmethod
    def compute_face_bounding_box(
        landmarks: List[LandmarkPoint], image_width: int, image_height: int, padding: float = 0.1
    ) -> Optional[Tuple[int, int, int, int]]:
        """Compute the overall bounding box enclosing all face landmarks."""
        if not landmarks:
            return None
        return EyeLandmarkExtractor._compute_bounding_box(landmarks, image_width, image_height, padding=padding)

    @staticmethod
    def _compute_bounding_box(
        pts: List[LandmarkPoint], width: int, height: int, padding: float = 0.1
    ) -> Tuple[int, int, int, int]:
        """Compute pixel bounding box (x_min, y_min, x_max, y_max) with safety clamping."""
        if not pts:
            return 0, 0, width, height

        xs = [pt.x * width for pt in pts]
        ys = [pt.y * height for pt in pts]

        x_min, x_max = min(xs), max(xs)
        y_min, y_max = min(ys), max(ys)

        box_w = x_max - x_min
        box_h = y_max - y_min

        pad_x = box_w * padding
        pad_y = box_h * padding

        clamped_x_min = int(max(0, math.floor(x_min - pad_x)))
        clamped_y_min = int(max(0, math.floor(y_min - pad_y)))
        clamped_x_max = int(min(width - 1, math.ceil(x_max + pad_x)))
        clamped_y_max = int(min(height - 1, math.ceil(y_max + pad_y)))

        return clamped_x_min, clamped_y_min, clamped_x_max, clamped_y_max
