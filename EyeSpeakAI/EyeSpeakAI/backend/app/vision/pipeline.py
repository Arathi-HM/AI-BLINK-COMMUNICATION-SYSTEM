"""Vision Pipeline: High-level orchestrator connecting detector, extractor, and visualizer."""

import logging
from typing import Optional, Tuple

import numpy as np

from app.vision.detector import FaceLandmarkDetector
from app.vision.eye_extractor import EyeLandmarkExtractor
from app.vision.gesture_detector import HandGestureDetector, gesture_detector
from app.vision.schemas import FaceLandmarksResult
from app.vision.visualizer import VisionVisualizer

logger = logging.getLogger("eyespeak.vision.pipeline")


class VisionPipeline:
    """End-to-end computer vision processing pipeline for EyeSpeakAI."""

    def __init__(
        self,
        detector: Optional[FaceLandmarkDetector] = None,
        visualizer: Optional[VisionVisualizer] = None,
    ):
        self.detector = detector or FaceLandmarkDetector()
        self.visualizer = visualizer or VisionVisualizer()
        self.extractor = EyeLandmarkExtractor()
        self.gesture_detector = gesture_detector

    def process_frame(
        self,
        bgr_frame: np.ndarray,
        render_visualization: bool = True,
        fps: float = 0.0,
    ) -> Tuple[FaceLandmarksResult, Optional[np.ndarray]]:
        """Process a single video frame to extract facial, eye, and iris landmarks.

        Args:
            bgr_frame: OpenCV BGR image frame (H, W, 3).
            render_visualization: Whether to render visual annotations.
            fps: Current measured camera/system FPS.

        Returns:
            Tuple of (result: FaceLandmarksResult, annotated_frame: Optional[np.ndarray])
        """
        if bgr_frame is None or bgr_frame.size == 0:
            empty_result = FaceLandmarksResult(
                face_detected=False,
                error_message="Empty or invalid image frame provided.",
            )
            return empty_result, None

        h, w = bgr_frame.shape[:2]

        # 1. Face Landmark Detection
        detected, landmarks, elapsed_ms = self.detector.detect(bgr_frame)

        if not detected or not landmarks:
            result = FaceLandmarksResult(
                face_detected=False,
                confidence=0.0,
                processing_time_ms=elapsed_ms,
            )
            annotated_frame = self.visualizer.render(bgr_frame, result, fps=fps) if render_visualization else None
            return result, annotated_frame

        # 2. Extract Eye and Iris Landmarks
        left_eye = self.extractor.extract_left_eye(landmarks, w, h)
        right_eye = self.extractor.extract_right_eye(landmarks, w, h)
        left_iris = self.extractor.extract_left_iris(landmarks, w, h)
        right_iris = self.extractor.extract_right_iris(landmarks, w, h)
        face_bbox = self.extractor.compute_face_bounding_box(landmarks, w, h)

        result = FaceLandmarksResult(
            face_detected=True,
            confidence=0.9,
            all_landmarks=landmarks,
            left_eye=left_eye,
            right_eye=right_eye,
            left_iris=left_iris,
            right_iris=right_iris,
            face_bounding_box_px=face_bbox,
            processing_time_ms=elapsed_ms,
        )

        # 3. Render Visual Annotations
        annotated_frame = self.visualizer.render(bgr_frame, result, fps=fps) if render_visualization else None

        return result, annotated_frame

    def close(self) -> None:
        """Release detector resources."""
        if self.detector is not None:
            self.detector.close()
