"""Feature Extractor: Computes relative iris ratios and head displacement vectors."""

from typing import Optional, Tuple

import numpy as np

from app.blink.ear import compute_eye_aspect_ratio
from app.gaze.schemas import GazeFeatureVector
from app.vision.schemas import EyeLandmarks, FaceLandmarksResult, IrisLandmarks, LandmarkPoint


class GazeFeatureExtractor:
    """Extracts scale-invariant relative iris coordinates and head pose cues from facial landmarks."""

    @staticmethod
    def extract_features(
        result: FaceLandmarksResult,
        image_width: int = 1280,
        image_height: int = 720,
        timestamp: float = 0.0,
    ) -> GazeFeatureVector:
        """Extract ocular feature vector from a FaceLandmarksResult.

        Handles both-eye tracking as well as single-eye occlusion gracefully.
        """
        if not result.face_detected:
            return GazeFeatureVector(
                left_iris_x=0.5,
                left_iris_y=0.5,
                right_iris_x=0.5,
                right_iris_y=0.5,
                combined_iris_x=0.5,
                combined_iris_y=0.5,
                timestamp=timestamp,
                is_valid=False,
            )

        has_left = result.left_eye is not None and result.left_iris is not None
        has_right = result.right_eye is not None and result.right_iris is not None

        if not has_left and not has_right:
            return GazeFeatureVector(
                left_iris_x=0.5,
                left_iris_y=0.5,
                right_iris_x=0.5,
                right_iris_y=0.5,
                combined_iris_x=0.5,
                combined_iris_y=0.5,
                timestamp=timestamp,
                is_valid=False,
            )

        # 1. Compute Eye Openness (EAR)
        left_ear = compute_eye_aspect_ratio(result.left_eye, image_width, image_height) if has_left else 0.0
        right_ear = compute_eye_aspect_ratio(result.right_eye, image_width, image_height) if has_right else 0.0

        if has_left and has_right:
            ear = (left_ear + right_ear) / 2.0
        else:
            ear = left_ear if has_left else right_ear

        # Discard if eyes are closed / blinking
        if ear < 0.18:
            return GazeFeatureVector(
                left_iris_x=0.5,
                left_iris_y=0.5,
                right_iris_x=0.5,
                right_iris_y=0.5,
                combined_iris_x=0.5,
                combined_iris_y=0.5,
                ear=round(ear, 3),
                timestamp=timestamp,
                is_valid=False,
            )

        # 2. Extract Relative Iris Coordinates for Left Eye
        if has_left:
            l_rx, l_ry = GazeFeatureExtractor._compute_relative_iris_pos(
                result.left_eye, result.left_iris, is_left_eye=True
            )
        else:
            l_rx, l_ry = None, None

        # 3. Extract Relative Iris Coordinates for Right Eye
        if has_right:
            r_rx, r_ry = GazeFeatureExtractor._compute_relative_iris_pos(
                result.right_eye, result.right_iris, is_left_eye=False
            )
        else:
            r_rx, r_ry = None, None

        # 4. Resolve Combined Iris Ratios with single-eye fallback
        if l_rx is not None and r_rx is not None:
            comb_x = (l_rx + r_rx) / 2.0
            comb_y = (l_ry + r_ry) / 2.0
            left_x, left_y = l_rx, l_ry
            right_x, right_y = r_rx, r_ry
        elif l_rx is not None:
            comb_x, comb_y = l_rx, l_ry
            left_x, left_y = l_rx, l_ry
            right_x, right_y = l_rx, l_ry
        else:  # r_rx is not None
            comb_x, comb_y = r_rx, r_ry
            left_x, left_y = r_rx, r_ry
            right_x, right_y = r_rx, r_ry

        # 5. Extract Head Orientation Proxy
        head_dx, head_dy = GazeFeatureExtractor._compute_head_pose_proxy(result)

        return GazeFeatureVector(
            left_iris_x=round(left_x, 4),
            left_iris_y=round(left_y, 4),
            right_iris_x=round(right_x, 4),
            right_iris_y=round(right_y, 4),
            combined_iris_x=round(comb_x, 4),
            combined_iris_y=round(comb_y, 4),
            head_dx=round(head_dx, 4),
            head_dy=round(head_dy, 4),
            ear=round(ear, 3),
            timestamp=timestamp,
            is_valid=True,
        )

    @staticmethod
    def _compute_relative_iris_pos(
        eye: EyeLandmarks, iris: IrisLandmarks, is_left_eye: bool
    ) -> Tuple[float, float]:
        """Compute iris position relative to eye bounding corners [0.0, 1.0]."""
        iris_p = iris.center

        # Horizontal span
        p_outer = eye.outer_canthus
        p_inner = eye.inner_canthus

        if is_left_eye:
            h_span = abs(p_inner.x - p_outer.x)
            min_x = min(p_inner.x, p_outer.x)
            rel_x = (iris_p.x - min_x) / max(1e-4, h_span)
        else:
            h_span = abs(p_outer.x - p_inner.x)
            min_x = min(p_inner.x, p_outer.x)
            rel_x = (iris_p.x - min_x) / max(1e-4, h_span)

        # Vertical span
        p_top = eye.top_eyelid
        p_bottom = eye.bottom_eyelid
        v_span = abs(p_bottom.y - p_top.y)
        min_y = min(p_top.y, p_bottom.y)
        rel_y = (iris_p.y - min_y) / max(1e-4, v_span)

        # Clamp safely to [0.05, 0.95]
        rel_x = float(np.clip(rel_x, 0.05, 0.95))
        rel_y = float(np.clip(rel_y, 0.05, 0.95))

        return rel_x, rel_y

    @staticmethod
    def _compute_head_pose_proxy(result: FaceLandmarksResult) -> Tuple[float, float]:
        """Compute relative head orientation displacement (Nose position vs Eye midpoint)."""
        if not result.all_landmarks or len(result.all_landmarks) < 168:
            return 0.0, 0.0

        nose = result.all_landmarks[1]
        mid_eyes = result.all_landmarks[168]

        dx = nose.x - mid_eyes.x
        dy = nose.y - mid_eyes.y

        return float(dx * 5.0), float(dy * 5.0)
