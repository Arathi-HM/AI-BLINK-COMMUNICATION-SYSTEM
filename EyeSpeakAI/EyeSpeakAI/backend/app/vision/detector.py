"""Face Landmark Detector using MediaPipe FaceLandmarker Tasks API."""

import logging
import os
import time
import urllib.request
from pathlib import Path
from typing import List, Optional, Tuple

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from app.vision.schemas import LandmarkPoint

logger = logging.getLogger("eyespeak.vision.detector")

# Official Google MediaPipe Face Landmarker Model Asset URL
DEFAULT_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task"
)


class FaceLandmarkDetector:
    """Wrapper around MediaPipe FaceLandmarker for high-performance facial landmark detection."""

    def __init__(
        self,
        model_path: Optional[str] = None,
        min_face_detection_confidence: float = 0.5,
        min_face_presence_confidence: float = 0.5,
        min_tracking_confidence: float = 0.5,
        num_faces: int = 2,  # Detect up to 2 faces so we can safely filter for the primary patient
    ):
        self.min_detection_confidence = min_face_detection_confidence
        self.min_presence_confidence = min_face_presence_confidence
        self.min_tracking_confidence = min_tracking_confidence
        self.num_faces = num_faces

        # Resolve or download model file
        self.model_path = model_path or self._resolve_model_path()
        self._ensure_model_exists(self.model_path)

        self._detector: Optional[vision.FaceLandmarker] = None
        self._initialize_detector()

    def _resolve_model_path(self) -> str:
        """Resolve the local filesystem path to store the model asset."""
        base_dir = Path(__file__).resolve().parent / "models"
        base_dir.mkdir(parents=True, exist_ok=True)
        return str(base_dir / "face_landmarker.task")

    def _ensure_model_exists(self, path: str) -> None:
        """Verify that the model file exists, or download it automatically."""
        if not os.path.exists(path) or os.path.getsize(path) < 1000:
            logger.info("Downloading MediaPipe Face Landmarker model asset to: %s ...", path)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            urllib.request.urlretrieve(DEFAULT_MODEL_URL, path)
            logger.info("Model download complete (size: %d bytes).", os.path.getsize(path))

    def _initialize_detector(self) -> None:
        """Initialize the MediaPipe FaceLandmarker instance."""
        base_options = python.BaseOptions(model_asset_path=self.model_path)
        options = vision.FaceLandmarkerOptions(
            base_options=base_options,
            output_face_blendshapes=False,
            output_facial_transformation_matrixes=False,
            num_faces=self.num_faces,
            min_face_detection_confidence=self.min_detection_confidence,
            min_face_presence_confidence=self.min_presence_confidence,
            min_tracking_confidence=self.min_tracking_confidence,
            running_mode=vision.RunningMode.IMAGE,
        )
        self._detector = vision.FaceLandmarker.create_from_options(options)
        logger.info("MediaPipe FaceLandmarker initialized successfully.")

    def detect(self, bgr_frame: np.ndarray) -> Tuple[bool, List[LandmarkPoint], float]:
        """Detect face landmarks in a single BGR video frame.

        Args:
            bgr_frame: OpenCV BGR image frame (H, W, 3).

        Returns:
            Tuple of (face_detected: bool, landmarks: List[LandmarkPoint], elapsed_ms: float)
        """
        if bgr_frame is None or bgr_frame.size == 0 or self._detector is None:
            return False, [], 0.0

        h, w = bgr_frame.shape[:2]
        if h < 10 or w < 10:
            return False, [], 0.0

        t_start = time.perf_counter()

        try:
            # MediaPipe expects RGB format
            rgb_frame = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

            detection_result = self._detector.detect(mp_image)
            elapsed_ms = (time.perf_counter() - t_start) * 1000.0

            if not detection_result.face_landmarks or len(detection_result.face_landmarks) == 0:
                return False, [], elapsed_ms

            # Select primary face if multiple faces are present
            raw_primary_landmarks = self._select_primary_face(detection_result.face_landmarks, w, h)

            # Convert to structured LandmarkPoint list
            structured_landmarks = [
                LandmarkPoint(
                    x=float(lm.x),
                    y=float(lm.y),
                    z=float(lm.z) if hasattr(lm, "z") else 0.0,
                    visibility=float(lm.visibility) if hasattr(lm, "visibility") and lm.visibility is not None else 1.0,
                    presence=float(lm.presence) if hasattr(lm, "presence") and lm.presence is not None else 1.0,
                )
                for lm in raw_primary_landmarks
            ]

            return True, structured_landmarks, elapsed_ms

        except Exception as e:
            elapsed_ms = (time.perf_counter() - t_start) * 1000.0
            logger.error("Error during facial landmark detection: %s", e, exc_info=True)
            return False, [], elapsed_ms

    def _select_primary_face(self, faces_landmarks: list, width: int, height: int) -> list:
        """Select the primary patient face when multiple faces are detected.

        Uses face bounding box area and center proximity to pick the most prominent face.
        """
        if len(faces_landmarks) == 1:
            return faces_landmarks[0]

        best_score = -1.0
        best_face = faces_landmarks[0]
        center_x, center_y = 0.5, 0.5

        for face in faces_landmarks:
            xs = [lm.x for lm in face]
            ys = [lm.y for lm in face]
            min_x, max_x = min(xs), max(xs)
            min_y, max_y = min(ys), max(ys)

            area = (max_x - min_x) * (max_y - min_y)
            face_center_x = (min_x + max_x) / 2.0
            face_center_y = (min_y + max_y) / 2.0

            # Distance penalty from image center
            dist_sq = (face_center_x - center_x) ** 2 + (face_center_y - center_y) ** 2
            score = area / (1.0 + 2.0 * dist_sq)

            if score > best_score:
                best_score = score
                best_face = face

        return best_face

    def close(self) -> None:
        """Release detector resources."""
        if self._detector is not None:
            try:
                self._detector.close()
            except Exception as e:
                logger.error("Error closing FaceLandmarker: %s", e)
            self._detector = None
