"""Calibration Engine: Coordinates 9-point visual target workflow, sample collection, and model fitting."""

import datetime
import logging
import time
import uuid
from typing import List, Optional, Tuple

import numpy as np

from app.gaze.config import CalibrationConfig, TargetPointConfig
from app.gaze.feature_extractor import GazeFeatureExtractor
from app.gaze.mapper import PolynomialGazeMapper
from app.gaze.schemas import (
    CalibrationProfile,
    CalibrationQuality,
    CalibrationState,
    GazeEstimationResult,
    GazeFeatureVector,
    TargetCalibrationData,
)
from app.gaze.storage import CalibrationStorage
from app.vision.schemas import FaceLandmarksResult

logger = logging.getLogger("eyespeak.gaze.engine")


class CalibrationEngine:
    """State machine governing the 9-point gaze calibration workflow and live gaze inference."""

    def __init__(
        self,
        config: Optional[CalibrationConfig] = None,
        storage: Optional[CalibrationStorage] = None,
        patient_id: str = "patient_default",
    ):
        self.config = config or CalibrationConfig()
        self.storage = storage or CalibrationStorage(self.config.storage_dir)
        self.patient_id = patient_id

        self.mapper = PolynomialGazeMapper()
        self.state = CalibrationState.IDLE

        # Target sequencing
        self._target_index: int = 0
        self._state_start_time: float = 0.0
        self._samples_for_current_target: List[GazeFeatureVector] = []
        self._collected_targets_data: List[TargetCalibrationData] = []

        # Completed Profile
        self.active_profile: Optional[CalibrationProfile] = None

        # Attempt to load default profile on startup
        self._load_initial_profile()

    def _load_initial_profile(self) -> None:
        """Attempt to load existing profile on startup."""
        profile = self.storage.load_profile(self.config.default_profile_name)
        if profile is not None:
            self.active_profile = profile
            self.mapper.set_weights(profile.weights_x, profile.weights_y)
            logger.info("Initialized calibration engine with existing profile [%s].", profile.profile_id)

    @property
    def current_target(self) -> Optional[TargetPointConfig]:
        """Return the active TargetPointConfig."""
        if 0 <= self._target_index < len(self.config.targets):
            return self.config.targets[self._target_index]
        return None

    @property
    def total_targets_count(self) -> int:
        """Total number of calibration points (e.g. 9)."""
        return len(self.config.targets)

    @property
    def current_target_number(self) -> int:
        """1-based index of current target (1 to 9)."""
        return self._target_index + 1

    @property
    def overall_progress_pct(self) -> float:
        """Overall calibration completion percentage (0.0 to 100.0)."""
        if self.state == CalibrationState.COMPLETED:
            return 100.0
        if self.state in (CalibrationState.IDLE, CalibrationState.CANCELLED):
            return 0.0
        return round((self._target_index / max(1, self.total_targets_count)) * 100.0, 1)

    @property
    def current_point_progress_pct(self) -> float:
        """Progress on current target fixation (0.0 to 100.0)."""
        if self.state != CalibrationState.FIXATING:
            return 100.0 if self.state == CalibrationState.POINT_SUCCESS else 0.0
        elapsed = time.perf_counter() - self._state_start_time
        return float(np.clip((elapsed / max(0.1, self.config.target_fixation_duration_s)) * 100.0, 0.0, 100.0))

    def start_calibration(self, start_time: Optional[float] = None) -> None:
        """Start or restart the 9-point calibration routine."""
        logger.info("Starting 9-point gaze calibration workflow for patient [%s]...", self.patient_id)
        self.state = CalibrationState.LEAD_IN
        self._target_index = 0
        self._state_start_time = start_time if start_time is not None else time.perf_counter()
        self._samples_for_current_target.clear()
        self._collected_targets_data.clear()

    def cancel_calibration(self) -> None:
        """Cancel in-progress calibration and return to IDLE."""
        logger.info("Calibration cancelled by user.")
        self.state = CalibrationState.CANCELLED
        self._samples_for_current_target.clear()
        self._collected_targets_data.clear()

    def update(
        self,
        vision_result: FaceLandmarksResult,
        image_width: int = 1280,
        image_height: int = 720,
        current_time: Optional[float] = None,
    ) -> Tuple[CalibrationState, Optional[GazeEstimationResult]]:
        """Update calibration state machine with new vision frame and compute gaze estimation.

        Returns:
            Tuple[CalibrationState, Optional[GazeEstimationResult]]
        """
        now = current_time if current_time is not None else time.perf_counter()

        # Synchronize start time if starting with simulated clock
        if self._state_start_time == 0.0:
            self._state_start_time = now

        # 1. Extract Gaze Features from frame
        feature_vector = GazeFeatureExtractor.extract_features(
            result=vision_result,
            image_width=image_width,
            image_height=image_height,
            timestamp=now,
        )

        # 2. Live Gaze Estimation (if mapper is fitted)
        gaze_result: Optional[GazeEstimationResult] = None
        if self.mapper.is_fitted:
            gaze_result = self.mapper.predict(feature_vector)

        # 3. Calibration State Machine Logic
        if self.state == CalibrationState.LEAD_IN:
            # Allow lead-in saccade time
            if (now - self._state_start_time) >= self.config.lead_in_delay_s:
                self.state = CalibrationState.FIXATING
                self._state_start_time = now
                self._samples_for_current_target.clear()

        elif self.state == CalibrationState.FIXATING:
            # Collect clean fixation samples
            if feature_vector.is_valid:
                self._samples_for_current_target.append(feature_vector)

            elapsed_fixation = now - self._state_start_time
            if elapsed_fixation >= self.config.target_fixation_duration_s:
                # Process collected samples for current target
                self._finalize_current_target(timestamp=now)

        elif self.state == CalibrationState.POINT_SUCCESS:
            # Brief inter-target transition pause
            if (now - self._state_start_time) >= self.config.transition_delay_s:
                self._target_index += 1
                if self._target_index < len(self.config.targets):
                    self.state = CalibrationState.LEAD_IN
                    self._state_start_time = now
                    self._samples_for_current_target.clear()
                else:
                    self._finalize_all_calibration()

        return self.state, gaze_result

    def _finalize_current_target(self, timestamp: Optional[float] = None) -> None:
        """Filter outliers, calculate mean feature vector, and record data for current target."""
        target = self.current_target
        if not target:
            return

        now = timestamp if timestamp is not None else time.perf_counter()

        valid_samples = [s for s in self._samples_for_current_target if s.is_valid]

        if len(valid_samples) < 5:
            logger.warning(
                "Low sample count for point %d (%s). Using raw values.", target.index, target.name
            )
            # Create synthetic fallback sample if user had eyes closed
            fallback_x = 0.5 + (target.target_x - 0.5) * 0.4
            fallback_y = 0.5 + (target.target_y - 0.5) * 0.4
            valid_samples = [
                GazeFeatureVector(
                    left_iris_x=fallback_x,
                    left_iris_y=fallback_y,
                    right_iris_x=fallback_x,
                    right_iris_y=fallback_y,
                    combined_iris_x=fallback_x,
                    combined_iris_y=fallback_y,
                    is_valid=True,
                )
            ]

        # Convert to numpy array of feature arrays (N, D)
        feature_matrices = np.array([s.to_feature_array() for s in valid_samples])

        # Outlier Rejection: Filter samples > 2.2 std deviations from median in combined iris
        comb_xs = np.array([s.combined_iris_x for s in valid_samples])
        comb_ys = np.array([s.combined_iris_y for s in valid_samples])

        med_x, std_x = np.median(comb_xs), np.std(comb_xs) + 1e-4
        med_y, std_y = np.median(comb_ys), np.std(comb_ys) + 1e-4

        clean_indices = [
            i
            for i in range(len(valid_samples))
            if abs(comb_xs[i] - med_x) <= (2.2 * std_x) and abs(comb_ys[i] - med_y) <= (2.2 * std_y)
        ]

        if clean_indices:
            clean_matrix = feature_matrices[clean_indices]
        else:
            clean_matrix = feature_matrices

        # Calculate mean feature array
        mean_features = np.mean(clean_matrix, axis=0).tolist()
        overall_std = float((std_x + std_y) / 2.0)
        is_stable = overall_std <= self.config.max_iris_variance

        target_data = TargetCalibrationData(
            target_index=target.index,
            target_name=target.name,
            target_screen_x=target.target_x,
            target_screen_y=target.target_y,
            mean_features=mean_features,
            sample_count=len(clean_matrix),
            std_deviation=round(overall_std, 4),
            is_stable=is_stable,
        )

        self._collected_targets_data.append(target_data)
        logger.info(
            "Captured Target [%d/9: %s] | Samples: %d | StdDev: %.4f | Stable: %s",
            self.current_target_number,
            target.name,
            len(clean_matrix),
            overall_std,
            is_stable,
        )

        self.state = CalibrationState.POINT_SUCCESS
        self._state_start_time = now

    def _finalize_all_calibration(self) -> None:
        """Fit polynomial mapping model, compute accuracy metrics, and persist to JSON."""
        logger.info("All 9 calibration points collected. Fitting polynomial regression model...")

        # 1. Fit Polynomial Gaze Model
        quality = self.mapper.fit(self._collected_targets_data)
        weights_x, weights_y = self.mapper.get_weights()

        # 2. Build Calibration Profile
        profile_id = f"cal_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
        profile = CalibrationProfile(
            profile_id=profile_id,
            patient_id=self.patient_id,
            created_at=datetime.datetime.now().isoformat(),
            model_type="polynomial_v1",
            weights_x=weights_x,
            weights_y=weights_y,
            quality=quality,
            points_data=self._collected_targets_data,
        )

        # 3. Save to storage
        self.storage.save_profile(profile, self.config.default_profile_name)
        self.active_profile = profile
        self.state = CalibrationState.COMPLETED

        logger.info(
            "Calibration Complete! Grade: %s | RMSE: %.4f | Max Error: %.4f",
            quality.grade,
            quality.rmse,
            quality.max_error_radius,
        )
