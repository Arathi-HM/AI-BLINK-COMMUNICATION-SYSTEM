"""Unit tests for GazeEstimator, GazeKalmanFilter, coordinate conversion, and confidence logic."""

import pytest
import numpy as np

from app.gaze.estimator import FixationState, GazeEstimator, GazeTelemetry
from app.gaze.kalman import GazeKalmanFilter
from app.gaze.mapper import PolynomialGazeMapper
from app.gaze.schemas import GazeFeatureVector, TargetCalibrationData
from app.vision.schemas import EyeLandmarks, FaceLandmarksResult, IrisLandmarks, LandmarkPoint


def create_fitted_polynomial_mapper() -> PolynomialGazeMapper:
    """Helper creating a pre-fitted PolynomialGazeMapper with calibrated synthetic grid."""
    targets_data = []
    for tx in (0.15, 0.50, 0.85):
        for ty in (0.15, 0.50, 0.85):
            rx = 0.5 + (tx - 0.5) * 0.5
            ry = 0.5 + (ty - 0.5) * 0.5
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
                    target_index=len(targets_data),
                    target_name="Point",
                    target_screen_x=tx,
                    target_screen_y=ty,
                    mean_features=feat_vec.to_feature_array().tolist(),
                    sample_count=20,
                    std_deviation=0.01,
                    is_stable=True,
                )
            )

    mapper = PolynomialGazeMapper(ridge_lambda=1e-4)
    mapper.fit(targets_data)
    return mapper


def create_mock_face(
    iris_rx: float = 0.5,
    iris_ry: float = 0.5,
    has_left: bool = True,
    has_right: bool = True,
    ear_openness: float = 1.0,
) -> FaceLandmarksResult:
    """Helper generating FaceLandmarksResult with customizable eye availability and openness."""
    # Left eye on viewer's left [0.35, 0.45]
    l_outer = LandmarkPoint(x=0.35, y=0.30)
    l_inner = LandmarkPoint(x=0.45, y=0.30)
    v_gap = 0.040 * ear_openness + 0.005
    l_top = LandmarkPoint(x=0.40, y=0.30 - v_gap / 2)
    l_bottom = LandmarkPoint(x=0.40, y=0.30 + v_gap / 2)

    l_iris_x = l_outer.x + (l_inner.x - l_outer.x) * iris_rx
    l_iris_y = l_top.y + (l_bottom.y - l_top.y) * iris_ry

    left_iris = IrisLandmarks(
        center=LandmarkPoint(x=l_iris_x, y=l_iris_y),
        boundary_landmarks=[],
        center_px=(int(l_iris_x * 1280), int(l_iris_y * 720)),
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

    # Right eye on viewer's right [0.55, 0.65] (inner canthus at 0.55, outer canthus at 0.65)
    r_inner = LandmarkPoint(x=0.55, y=0.30)
    r_outer = LandmarkPoint(x=0.65, y=0.30)
    r_top = LandmarkPoint(x=0.60, y=0.30 - v_gap / 2)
    r_bottom = LandmarkPoint(x=0.60, y=0.30 + v_gap / 2)

    r_iris_x = r_inner.x + (r_outer.x - r_inner.x) * iris_rx
    r_iris_y = r_top.y + (r_bottom.y - r_top.y) * iris_ry

    right_iris = IrisLandmarks(
        center=LandmarkPoint(x=r_iris_x, y=r_iris_y),
        boundary_landmarks=[],
        center_px=(int(r_iris_x * 1280), int(r_iris_y * 720)),
        radius_px=6.0,
    )
    right_eye = EyeLandmarks(
        contour_landmarks=[r_inner, r_outer, r_top, r_bottom],
        inner_canthus=r_inner,
        outer_canthus=r_outer,
        top_eyelid=r_top,
        bottom_eyelid=r_bottom,
        bounding_box_px=(700, 180, 900, 240),
        key_ear_landmarks=[r_outer, r_top, r_top, r_inner, r_bottom, r_bottom],
    )

    all_lms = [LandmarkPoint(0.5, 0.5) for _ in range(478)]
    all_lms[1] = LandmarkPoint(x=0.5, y=0.30)
    all_lms[168] = LandmarkPoint(x=0.5, y=0.30)

    return FaceLandmarksResult(
        face_detected=True,
        confidence=0.95,
        all_landmarks=all_lms,
        left_eye=left_eye if has_left else None,
        right_eye=right_eye if has_right else None,
        left_iris=left_iris if has_left else None,
        right_iris=right_iris if has_right else None,
    )


def test_kalman_filter_smoothing_and_velocity():
    """Verify that GazeKalmanFilter smooths noise and estimates velocity."""
    kf = GazeKalmanFilter(initial_x=0.5, initial_y=0.5)

    # Feed a noisy stationary series around 0.5, 0.5
    noisy_inputs = [0.5 + 0.05 * np.sin(i) for i in range(20)]
    smoothed_outputs = []

    for val in noisy_inputs:
        sx, sy, vx, vy = kf.update(meas_x=val, meas_y=0.5, dt=0.033)
        smoothed_outputs.append(sx)

    # Variance of smoothed outputs should be lower than raw noisy inputs
    assert np.var(smoothed_outputs) < np.var(noisy_inputs)
    assert 0.40 <= smoothed_outputs[-1] <= 0.60


def test_coordinate_conversion_to_pixel():
    """Verify coordinate conversion from normalized [0, 1] to pixel space across different resolutions."""
    mapper = create_fitted_polynomial_mapper()
    estimator = GazeEstimator(mapper=mapper, screen_width=1920, screen_height=1080)

    # Center gaze
    face = create_mock_face(iris_rx=0.5, iris_ry=0.5)
    telemetry = estimator.estimate(face, screen_width=1920, screen_height=1080)

    assert telemetry.is_valid is True
    assert 0.40 <= telemetry.norm_x <= 0.60
    assert 0.40 <= telemetry.norm_y <= 0.60
    # Pixel coordinates should scale properly to 1920x1080
    assert int(round(telemetry.norm_x * 1919)) == telemetry.screen_x
    assert int(round(telemetry.norm_y * 1079)) == telemetry.screen_y


def test_movement_mode_uses_iris_displacement_as_input():
    """Verify movement mode accumulates iris movement instead of using absolute gaze mapping."""
    estimator = GazeEstimator(mapper=create_fitted_polynomial_mapper(), movement_mode=True, movement_gain=2.0)

    first = estimator.estimate(create_mock_face(iris_rx=0.5, iris_ry=0.5), current_time=1.0)
    steady = estimator.estimate(create_mock_face(iris_rx=0.5, iris_ry=0.5), current_time=1.033)
    moved = estimator.estimate(create_mock_face(iris_rx=0.6, iris_ry=0.4), current_time=1.066)

    assert first.norm_x == pytest.approx(0.5, abs=0.02)
    assert steady.norm_x == pytest.approx(first.norm_x, abs=0.02)
    assert moved.raw_norm_x > steady.raw_norm_x
    assert moved.raw_norm_y < steady.raw_norm_y


def test_single_eye_loss_fallback():
    """Verify estimator handles loss of one eye and continues tracking with adjusted confidence."""
    mapper = create_fitted_polynomial_mapper()
    estimator = GazeEstimator(mapper=mapper)

    # 1. Dual eye tracking
    dual_face = create_mock_face(iris_rx=0.5, iris_ry=0.5, has_left=True, has_right=True)
    dual_telem = estimator.estimate(dual_face)
    assert dual_telem.is_valid is True
    assert dual_telem.is_left_eye_tracked is True
    assert dual_telem.is_right_eye_tracked is True

    # 2. Left eye only (Right eye occluded)
    left_only_face = create_mock_face(iris_rx=0.5, iris_ry=0.5, has_left=True, has_right=False)
    left_telem = estimator.estimate(left_only_face)
    assert left_telem.is_valid is True
    assert left_telem.is_left_eye_tracked is True
    assert left_telem.is_right_eye_tracked is False

    # 3. Right eye only (Left eye occluded)
    right_only_face = create_mock_face(iris_rx=0.5, iris_ry=0.5, has_left=False, has_right=True)
    right_telem = estimator.estimate(right_only_face)
    assert right_telem.is_valid is True
    assert right_telem.is_left_eye_tracked is False
    assert right_telem.is_right_eye_tracked is True


def test_blinking_frame_rejection():
    """Verify that blinking / closed eyes frames are rejected without jumping cursor."""
    mapper = create_fitted_polynomial_mapper()
    estimator = GazeEstimator(mapper=mapper)

    # Open eyes
    open_face = create_mock_face(iris_rx=0.5, iris_ry=0.5, ear_openness=1.0)
    telem1 = estimator.estimate(open_face)
    assert telem1.is_valid is True

    # Closed eyes (blink)
    closed_face = create_mock_face(iris_rx=0.5, iris_ry=0.5, ear_openness=0.0)
    telem2 = estimator.estimate(closed_face)
    assert telem2.is_valid is False
    assert telem2.fixation_state == FixationState.UNSTABLE
    # Cursor position holds previous valid coordinate rather than jumping to (0,0)
    assert telem2.norm_x == telem1.norm_x


def test_fixation_stability_classification():
    """Verify fixation stability score identifies static gaze vs moving saccades."""
    mapper = create_fitted_polynomial_mapper()
    estimator = GazeEstimator(mapper=mapper)
    estimator.reset_filter(0.5, 0.5)

    t = 100.0
    # Stationary gaze for 20 frames
    for _ in range(20):
        face = create_mock_face(iris_rx=0.5, iris_ry=0.5)
        telem = estimator.estimate(face, current_time=t)
        t += 0.033

    assert telem.fixation_state == FixationState.FIXATED
    assert telem.fixation_stability >= 0.70
    assert telem.confidence >= 0.70
