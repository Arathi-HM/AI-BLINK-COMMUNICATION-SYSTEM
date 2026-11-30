"""Gaze Estimator: Computes smoothed screen gaze coordinates, fixation stability, and confidence."""

import logging
import math
import time
from collections import deque
from dataclasses import dataclass, field
from enum import Enum
from typing import Deque, Optional, Tuple

import numpy as np

from app.blink.ear import compute_eye_aspect_ratio
from app.gaze.feature_extractor import GazeFeatureExtractor
from app.gaze.kalman import GazeKalmanFilter
from app.gaze.mapper import BaseGazeModel, PolynomialGazeMapper
from app.gaze.schemas import CalibrationProfile, GazeEstimationResult, GazeFeatureVector
from app.gaze.storage import CalibrationStorage
from app.vision.schemas import FaceLandmarksResult

logger = logging.getLogger("eyespeak.gaze.estimator")


class FixationState(str, Enum):
    """Classification of instantaneous gaze fixation behavior."""

    FIXATED = "fixated"          # Stable fixation on target point
    TRANSITING = "transiting"    # Moving eyes across screen (saccade)
    UNSTABLE = "unstable"        # High variance / low confidence
    LOST = "lost"                # Face or eyes not detected


@dataclass
class GazeTelemetry:
    """Complete real-time gaze estimation packet."""

    # Normalized Screen Coordinates [0.0, 1.0]
    norm_x: float = 0.5
    norm_y: float = 0.5

    # Screen Pixel Coordinates
    screen_x: int = 640
    screen_y: int = 360

    # Raw Unfiltered Coordinates
    raw_norm_x: float = 0.5
    raw_norm_y: float = 0.5

    # Velocity and Stability
    velocity_norm: float = 0.0
    fixation_stability: float = 0.0     # 0.0 (erratic/moving) to 1.0 (perfectly stable)
    fixation_state: FixationState = FixationState.LOST

    # Quality & Diagnostic
    confidence: float = 0.0
    is_valid: bool = False
    is_left_eye_tracked: bool = False
    is_right_eye_tracked: bool = False
    ear: float = 0.0
    timestamp: float = 0.0


class GazeEstimator:
    """Estimates real-time gaze coordinates from webcam landmarks using calibration mapping and Kalman smoothing."""

    def __init__(
        self,
        mapper: Optional[BaseGazeModel] = None,
        profile_path: Optional[str] = None,
        screen_width: int = 1280,
        screen_height: int = 720,
        movement_mode: bool = False,
        movement_gain: float = 2.5,
    ):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.movement_mode = movement_mode
        self.movement_gain = movement_gain

        self.mapper = mapper or PolynomialGazeMapper()
        self.kalman = GazeKalmanFilter(
            process_noise=1e-3,
            measurement_noise=1.5e-2,
            initial_x=0.5,
            initial_y=0.5,
        )

        # Rolling position buffer for fixation stability calculation (recent 15 frames)
        self._history_buffer: Deque[Tuple[float, float]] = deque(maxlen=15)
        self._last_timestamp: Optional[float] = None
        self._last_valid_telemetry: Optional[GazeTelemetry] = None
        self._last_movement_input: Optional[Tuple[float, float]] = None
        self._movement_position: Tuple[float, float] = (0.5, 0.5)

        # Load calibration if provided or load default only if no custom mapper was passed
        if profile_path:
            self.load_calibration(profile_path)
        elif mapper is None:
            self._load_default_calibration()

    def _load_default_calibration(self) -> bool:
        """Attempt to load default patient calibration profile on startup."""
        storage = CalibrationStorage()
        profile = storage.load_profile("patient_default.json")
        if profile is not None:
            self.mapper.set_weights(profile.weights_x, profile.weights_y)
            logger.info("GazeEstimator loaded default calibration profile [%s].", profile.profile_id)
            return True
        return False

    def load_calibration(self, profile_path: str) -> bool:
        """Load a specific calibration profile file."""
        storage = CalibrationStorage()
        profile = storage.load_profile(profile_path)
        if profile is not None:
            self.mapper.set_weights(profile.weights_x, profile.weights_y)
            logger.info("GazeEstimator loaded calibration profile [%s].", profile.profile_id)
            return True
        return False

    def reset_filter(self, initial_x: float = 0.5, initial_y: float = 0.5) -> None:
        """Reset the Kalman filter and temporal history buffer."""
        self.kalman.reset(initial_x, initial_y)
        self._history_buffer.clear()
        self._last_timestamp = None
        self._last_movement_input = None
        self._movement_position = (initial_x, initial_y)

    def estimate(
        self,
        vision_result: FaceLandmarksResult,
        screen_width: Optional[int] = None,
        screen_height: Optional[int] = None,
        current_time: Optional[float] = None,
    ) -> GazeTelemetry:
        """Estimate normalized and pixel screen gaze coordinates from face landmarks.

        Args:
            vision_result: Detected face and eye landmarks.
            screen_width: Optional override for screen pixel width.
            screen_height: Optional override for screen pixel height.
            current_time: Optional explicit timestamp.

        Returns:
            GazeTelemetry packet with coordinates, confidence, and fixation stability.
        """
        w = screen_width or self.screen_width
        h = screen_height or self.screen_height
        now = current_time if current_time is not None else time.perf_counter()

        dt = (now - self._last_timestamp) if self._last_timestamp is not None else 0.033
        self._last_timestamp = now

        # 1. Check Face Detection
        if vision_result is None or not vision_result.face_detected:
            return self._build_invalid_telemetry(w, h, now, FixationState.LOST)

        # 2. Extract Feature Vector and Handle Single-Eye Loss / Blinking
        has_left = vision_result.left_eye is not None and vision_result.left_iris is not None
        has_right = vision_result.right_eye is not None and vision_result.right_iris is not None

        if not has_left and not has_right:
            return self._build_invalid_telemetry(w, h, now, FixationState.LOST)

        # Extract features with robust fallback
        feat_vector = GazeFeatureExtractor.extract_features(vision_result, w, h, timestamp=now)

        if not feat_vector.is_valid or feat_vector.ear < 0.18:
            # Eyelids closed or blinking -> reject frame to prevent blink saccade jump
            return self._build_invalid_telemetry(w, h, now, FixationState.UNSTABLE, ear=feat_vector.ear)

        # Single eye confidence penalty
        single_eye_penalty = 1.0
        if not has_left or not has_right:
            single_eye_penalty = 0.82
            logger.debug("GazeEstimator tracking with single eye.")

        # 3. Convert ocular input into a screen measurement.
        if self.movement_mode:
            raw_x, raw_y = self._estimate_movement_position(feat_vector)
            raw_confidence = single_eye_penalty
        else:
            raw_pred = self.mapper.predict(feat_vector)
            raw_x = raw_pred.screen_x
            raw_y = raw_pred.screen_y
            raw_confidence = raw_pred.confidence * single_eye_penalty

        # 4. Temporal Kalman Smoothing
        smooth_x, smooth_y, vx, vy = self.kalman.update(
            meas_x=raw_x,
            meas_y=raw_y,
            dt=dt,
            confidence=raw_confidence,
        )

        # 5. Fixation Stability Analysis
        self._history_buffer.append((smooth_x, smooth_y))
        stability_score, fixation_state = self._evaluate_fixation_stability(vx, vy)

        # 6. Screen Pixel Coordinates
        pixel_x = int(round(smooth_x * (w - 1)))
        pixel_y = int(round(smooth_y * (h - 1)))

        # Composite Confidence
        composite_confidence = round(float(np.clip(raw_confidence * 0.7 + stability_score * 0.3, 0.1, 1.0)), 2)

        telemetry = GazeTelemetry(
            norm_x=round(smooth_x, 4),
            norm_y=round(smooth_y, 4),
            screen_x=pixel_x,
            screen_y=pixel_y,
            raw_norm_x=round(raw_x, 4),
            raw_norm_y=round(raw_y, 4),
            velocity_norm=round(math.hypot(vx, vy), 3),
            fixation_stability=round(stability_score, 2),
            fixation_state=fixation_state,
            confidence=composite_confidence,
            is_valid=True,
            is_left_eye_tracked=has_left,
            is_right_eye_tracked=has_right,
            ear=feat_vector.ear,
            timestamp=now,
        )

        self._last_valid_telemetry = telemetry
        return telemetry

    def _estimate_movement_position(self, feat_vector: GazeFeatureVector) -> Tuple[float, float]:
        """Move a persistent cursor from frame-to-frame iris displacement."""
        current_input = (feat_vector.combined_iris_x, feat_vector.combined_iris_y)
        if self._last_movement_input is None:
            self._last_movement_input = current_input
            return self._movement_position

        delta_x = current_input[0] - self._last_movement_input[0]
        delta_y = current_input[1] - self._last_movement_input[1]
        self._last_movement_input = current_input

        deadzone = 0.0015
        if abs(delta_x) < deadzone:
            delta_x = 0.0
        if abs(delta_y) < deadzone:
            delta_y = 0.0

        self._movement_position = (
            float(np.clip(self._movement_position[0] + delta_x * self.movement_gain, 0.0, 1.0)),
            float(np.clip(self._movement_position[1] + delta_y * self.movement_gain, 0.0, 1.0)),
        )
        return self._movement_position

    def _evaluate_fixation_stability(self, vx: float, vy: float) -> Tuple[float, FixationState]:
        """Compute spatial dispersion over recent history window and assign fixation state."""
        if len(self._history_buffer) < 4:
            return 0.5, FixationState.TRANSITING

        xs = [pt[0] for pt in self._history_buffer]
        ys = [pt[1] for pt in self._history_buffer]

        std_x = np.std(xs)
        std_y = np.std(ys)
        dispersion = math.hypot(std_x, std_y)
        speed = math.hypot(vx, vy)

        # Stability: 1.0 when dispersion and velocity are near zero, drops as gaze moves
        stability = float(np.clip(1.0 - (dispersion * 18.0) - (speed * 0.5), 0.0, 1.0))

        if dispersion < 0.035 and speed < 0.8:
            state = FixationState.FIXATED
        elif speed >= 0.8 or dispersion >= 0.06:
            state = FixationState.TRANSITING
        else:
            state = FixationState.UNSTABLE

        return stability, state

    def _build_invalid_telemetry(
        self,
        w: int,
        h: int,
        now: float,
        state: FixationState,
        ear: float = 0.0,
    ) -> GazeTelemetry:
        """Construct a telemetry packet when gaze tracking is temporarily lost or eyes are closed."""
        last_x = self._last_valid_telemetry.norm_x if self._last_valid_telemetry else 0.5
        last_y = self._last_valid_telemetry.norm_y if self._last_valid_telemetry else 0.5

        return GazeTelemetry(
            norm_x=last_x,
            norm_y=last_y,
            screen_x=int(round(last_x * (w - 1))),
            screen_y=int(round(last_y * (h - 1))),
            raw_norm_x=last_x,
            raw_norm_y=last_y,
            velocity_norm=0.0,
            fixation_stability=0.0,
            fixation_state=state,
            confidence=0.0,
            is_valid=False,
            ear=ear,
            timestamp=now,
        )
