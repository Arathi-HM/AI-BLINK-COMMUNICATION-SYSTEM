"""Unit tests for the 9-Point Gaze Calibration and Regression Mapping Subsystem."""

import os
import shutil
import tempfile
import pytest
import numpy as np

from app.gaze.config import CalibrationConfig, get_default_9_points
from app.gaze.engine import CalibrationEngine
from app.gaze.feature_extractor import GazeFeatureExtractor
from app.gaze.mapper import PolynomialGazeMapper
from app.gaze.schemas import (
    CalibrationProfile,
    CalibrationQuality,
    CalibrationState,
    GazeFeatureVector,
    TargetCalibrationData,
)
from app.gaze.storage import CalibrationStorage
from app.vision.schemas import EyeLandmarks, FaceLandmarksResult, IrisLandmarks, LandmarkPoint


def create_synthetic_face_for_gaze(iris_rx: float = 0.5, iris_ry: float = 0.5) -> FaceLandmarksResult:
    """Create a synthetic FaceLandmarksResult with controllable relative iris position."""
    # Eye bounding box in normalized space
    l_outer = LandmarkPoint(x=0.35, y=0.30)
    l_inner = LandmarkPoint(x=0.45, y=0.30)
    l_top = LandmarkPoint(x=0.40, y=0.27)
    l_bottom = LandmarkPoint(x=0.40, y=0.33)

    # Position iris center according to iris_rx, iris_ry
    iris_x = l_outer.x + (l_inner.x - l_outer.x) * iris_rx
    iris_y = l_top.y + (l_bottom.y - l_top.y) * iris_ry

    left_iris = IrisLandmarks(
        center=LandmarkPoint(x=iris_x, y=iris_y),
        boundary_landmarks=[],
        center_px=(int(iris_x * 1280), int(iris_y * 720)),
        radius_px=6.0,
    )
    left_eye = EyeLandmarks(
        contour_landmarks=[l_outer, l_inner, l_top, l_bottom],
        inner_canthus=l_inner,
        outer_canthus=l_outer,
        top_eyelid=l_top,
        bottom_eyelid=l_bottom,
        bounding_box_px=(400, 180, 600, 240),
        key_ear_landmarks=[l_outer, l_top, l_top, l_inner, l_bottom, l_bottom],
    )

    right_eye = left_eye
    right_iris = left_iris

    all_lms = [LandmarkPoint(0.5, 0.5) for _ in range(478)]
    all_lms[1] = LandmarkPoint(x=0.5, y=0.45)  # Nose tip
    all_lms[168] = LandmarkPoint(x=0.5, y=0.30)  # Glabella

    return FaceLandmarksResult(
        face_detected=True,
        confidence=0.95,
        all_landmarks=all_lms,
        left_eye=left_eye,
        right_eye=right_eye,
        left_iris=left_iris,
        right_iris=right_iris,
    )


def test_feature_extractor_valid_face():
    """Verify feature extractor extracts relative iris ratios and head displacement."""
    face = create_synthetic_face_for_gaze(iris_rx=0.75, iris_ry=0.25)
    feat = GazeFeatureExtractor.extract_features(face, 1280, 720, timestamp=1.0)

    assert feat.is_valid is True
    assert 0.65 <= feat.combined_iris_x <= 0.85
    assert 0.15 <= feat.combined_iris_y <= 0.35
    assert feat.ear >= 0.20


def test_feature_extractor_absent_face():
    """Verify feature extractor handles absent face safely."""
    empty_face = FaceLandmarksResult(face_detected=False)
    feat = GazeFeatureExtractor.extract_features(empty_face, 1280, 720)
    assert feat.is_valid is False
    assert feat.combined_iris_x == 0.5


def test_polynomial_gaze_mapper_fit_and_predict():
    """Verify PolynomialGazeMapper fits 9 calibration points with low RMSE and predicts screen coordinates."""
    targets = get_default_9_points()
    targets_data = []

    # Synthesize realistic linear + non-linear eye feature vectors for each target
    for t in targets:
        # Physical model: when looking right (tx > 0.5), iris moves right (rx > 0.5)
        rx = 0.5 + (t.target_x - 0.5) * 0.55
        ry = 0.5 + (t.target_y - 0.5) * 0.45
        feat_vec = GazeFeatureVector(
            left_iris_x=rx,
            left_iris_y=ry,
            right_iris_x=rx,
            right_iris_y=ry,
            combined_iris_x=rx,
            combined_iris_y=ry,
        )
        targets_data.append(
            TargetCalibrationData(
                target_index=t.index,
                target_name=t.name,
                target_screen_x=t.target_x,
                target_screen_y=t.target_y,
                mean_features=feat_vec.to_feature_array().tolist(),
                sample_count=30,
                std_deviation=0.01,
                is_stable=True,
            )
        )

    mapper = PolynomialGazeMapper(ridge_lambda=1e-4)
    quality = mapper.fit(targets_data)

    assert quality.rmse < 0.05, f"Expected RMSE < 0.05, got {quality.rmse}"
    assert quality.grade in ("EXCELLENT", "GOOD")
    assert mapper.is_fitted is True

    # Test prediction on Center target (0.5, 0.5)
    center_feat = GazeFeatureVector(
        left_iris_x=0.5, left_iris_y=0.5, right_iris_x=0.5, right_iris_y=0.5, combined_iris_x=0.5, combined_iris_y=0.5
    )
    center_pred = mapper.predict(center_feat)
    assert abs(center_pred.screen_x - 0.50) < 0.08
    assert abs(center_pred.screen_y - 0.50) < 0.08
    assert center_pred.is_valid is True


def test_calibration_storage_save_and_load():
    """Verify serialization and deserialization of CalibrationProfile to JSON."""
    temp_dir = tempfile.mkdtemp()
    try:
        storage = CalibrationStorage(storage_dir=temp_dir)

        quality = CalibrationQuality(
            rmse=0.032,
            mean_error_radius=0.028,
            max_error_radius=0.045,
            grade="EXCELLENT",
            per_point_errors=[0.03] * 9,
        )
        profile = CalibrationProfile(
            profile_id="test_patient_001",
            patient_id="patient_123",
            created_at="2026-09-01T12:00:00",
            model_type="polynomial_v1",
            weights_x=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8],
            weights_y=[0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1],
            quality=quality,
            points_data=[],
        )

        saved_path = storage.save_profile(profile, "profile_test.json")
        assert os.path.exists(saved_path)

        loaded = storage.load_profile("profile_test.json")
        assert loaded is not None
        assert loaded.profile_id == "test_patient_001"
        assert loaded.quality.grade == "EXCELLENT"
        assert loaded.weights_x == profile.weights_x
        assert loaded.weights_y == profile.weights_y
    finally:
        shutil.rmtree(temp_dir)


def test_calibration_engine_full_workflow():
    """Verify CalibrationEngine state machine advances through all 9 points and fits model."""
    temp_dir = tempfile.mkdtemp()
    try:
        config = CalibrationConfig(
            lead_in_delay_s=0.05,
            target_fixation_duration_s=0.10,
            transition_delay_s=0.05,
            storage_dir=temp_dir,
            default_profile_name="test_default.json",
        )
        storage = CalibrationStorage(storage_dir=temp_dir)
        engine = CalibrationEngine(config=config, storage=storage, patient_id="test_user")

        assert engine.state == CalibrationState.IDLE
        t = 100.0
        engine.start_calibration(start_time=t)
        assert engine.state == CalibrationState.LEAD_IN

        # Step through all 9 targets in simulated time
        for point_idx in range(9):
            # Target screen coords
            tgt = config.targets[point_idx]
            rx = 0.5 + (tgt.target_x - 0.5) * 0.5
            ry = 0.5 + (tgt.target_y - 0.5) * 0.5
            synthetic_face = create_synthetic_face_for_gaze(iris_rx=rx, iris_ry=ry)

            # 1. Lead-in phase (50ms)
            for _ in range(3):
                engine.update(synthetic_face, current_time=t)
                t += 0.020

            # 2. Fixation phase (100ms)
            for _ in range(6):
                engine.update(synthetic_face, current_time=t)
                t += 0.020

            # 3. Transition phase (80ms)
            for _ in range(4):
                engine.update(synthetic_face, current_time=t)
                t += 0.020

        assert engine.state == CalibrationState.COMPLETED
        assert engine.active_profile is not None
        assert engine.mapper.is_fitted is True
        assert len(engine.active_profile.points_data) == 9

        # Test live prediction after calibration
        face = create_synthetic_face_for_gaze(iris_rx=0.5, iris_ry=0.5)
        _, gaze = engine.update(face, current_time=t)
        assert gaze is not None
        assert gaze.is_valid is True
        assert 0.0 <= gaze.screen_x <= 1.0
        assert 0.0 <= gaze.screen_y <= 1.0

    finally:
        shutil.rmtree(temp_dir)
