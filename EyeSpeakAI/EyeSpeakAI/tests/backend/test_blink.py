"""Unit tests for the Intentional Blink Detection subsystem."""

import pytest
from app.blink.config import BlinkConfig
from app.blink.detector import IntentionalBlinkDetector
from app.blink.ear import compute_eye_aspect_ratio, compute_eye_openness_metrics
from app.blink.schemas import BlinkState, BlinkType
from app.vision.schemas import EyeLandmarks, FaceLandmarksResult, LandmarkPoint


def create_synthetic_eye(openness: float = 1.0) -> EyeLandmarks:
    """Helper to generate synthetic EyeLandmarks with controllable eyelid openness.

    openness = 1.0 -> Open eye (pixel EAR ~0.31)
    openness = 0.0 -> Closed eye (pixel EAR ~0.06)
    """
    # At 1280x720:
    # Horizontal span = 0.08 in x -> ~102.4 pixels
    p1 = LandmarkPoint(x=0.40, y=0.30)  # Outer corner (x=512, y=216)
    p4 = LandmarkPoint(x=0.48, y=0.30)  # Inner corner (x=614.4, y=216) -> h = 102.4 px

    # Vertical span in y:
    # When openness=1.0: y_gap = 0.045 -> 0.045 * 720 = 32.4 px -> v / h = 32.4 / 102.4 = ~0.316
    # When openness=0.0: y_gap = 0.008 -> 0.008 * 720 = 5.76 px -> v / h = 5.76 / 102.4 = ~0.056
    v_gap = 0.040 * openness + 0.008

    p2 = LandmarkPoint(x=0.425, y=0.30 - v_gap / 2)  # Top 1
    p3 = LandmarkPoint(x=0.455, y=0.30 - v_gap / 2)  # Top 2
    p6 = LandmarkPoint(x=0.425, y=0.30 + v_gap / 2)  # Bottom 1
    p5 = LandmarkPoint(x=0.455, y=0.30 + v_gap / 2)  # Bottom 2

    key_ear_pts = [p1, p2, p3, p4, p5, p6]
    contour = key_ear_pts + [LandmarkPoint(0.44, 0.30)]

    return EyeLandmarks(
        contour_landmarks=contour,
        inner_canthus=p4,
        outer_canthus=p1,
        top_eyelid=p2,
        bottom_eyelid=p6,
        bounding_box_px=(500, 200, 620, 240),
        key_ear_landmarks=key_ear_pts,
    )


def create_face_result(openness: float = 1.0) -> FaceLandmarksResult:
    """Helper to generate FaceLandmarksResult with left and right eyes."""
    left = create_synthetic_eye(openness=openness)
    right = create_synthetic_eye(openness=openness)
    return FaceLandmarksResult(
        face_detected=True,
        confidence=0.95,
        left_eye=left,
        right_eye=right,
    )


def test_ear_calculation_open_vs_closed():
    """Verify that EAR correctly reflects open vs closed eye geometry."""
    open_eye = create_synthetic_eye(openness=1.0)
    closed_eye = create_synthetic_eye(openness=0.0)

    open_ear = compute_eye_aspect_ratio(open_eye)
    closed_ear = compute_eye_aspect_ratio(closed_eye)

    assert open_ear >= 0.28, f"Expected open EAR >= 0.28, got {open_ear}"
    assert closed_ear <= 0.12, f"Expected closed EAR <= 0.12, got {closed_ear}"
    assert open_ear > closed_ear * 2.5


def test_ear_metrics_combined():
    """Verify combined EAR calculation."""
    open_left = create_synthetic_eye(openness=1.0)
    open_right = create_synthetic_eye(openness=1.0)

    l_ear, r_ear, comb_ear = compute_eye_openness_metrics(open_left, open_right)
    assert l_ear > 0.25
    assert r_ear > 0.25
    assert abs(comb_ear - ((l_ear + r_ear) / 2.0)) < 1e-3


def test_detector_involuntary_blink_rejection():
    """Verify that an involuntary fast blink (~120ms) is recorded but DOES NOT trigger intentional action."""
    config = BlinkConfig(
        ear_closed_threshold=0.18,
        ear_open_threshold=0.24,
        min_intentional_duration_ms=220.0,
        smoothing_alpha=1.0,  # Fast step response for deterministic unit test
    )
    detector = IntentionalBlinkDetector(config=config)

    t = 100.0

    # 1. Eyes Open for 3 frames (100ms)
    for _ in range(3):
        detector.update(create_face_result(openness=1.0), current_time=t)
        t += 0.033

    # 2. Eyes Close for ~120ms (4 frames)
    for _ in range(4):
        detector.update(create_face_result(openness=0.0), current_time=t)
        t += 0.030

    # 3. Eyes Re-Open
    state = detector.update(create_face_result(openness=1.0), current_time=t)

    assert state.total_involuntary_blinks == 1
    assert state.total_intentional_blinks == 0
    assert state.is_intentional_blink_active is False
    assert state.last_blink_event is not None
    assert state.last_blink_event.blink_type == BlinkType.INVOLUNTARY


def test_detector_intentional_blink_detection():
    """Verify that a voluntary conscious closure (~360ms) triggers INTENTIONAL BLINK with high confidence."""
    config = BlinkConfig(
        ear_closed_threshold=0.18,
        ear_open_threshold=0.24,
        min_intentional_duration_ms=220.0,
        max_intentional_duration_ms=850.0,
        ideal_intentional_duration_ms=380.0,
        smoothing_alpha=1.0,
    )
    detector = IntentionalBlinkDetector(config=config)

    t = 100.0

    # 1. Open eyes
    detector.update(create_face_result(openness=1.0), current_time=t)
    t += 0.033

    # 2. Close eyes for 360ms
    t_close_start = t
    while (t - t_close_start) < 0.360:
        state = detector.update(create_face_result(openness=0.0), current_time=t)
        assert state.is_closed is True
        t += 0.030

    # 3. Re-open eyes
    state_after_open = detector.update(create_face_result(openness=1.0), current_time=t)

    assert state_after_open.total_intentional_blinks == 1
    assert state_after_open.is_intentional_blink_active is True
    assert state_after_open.confidence >= 0.70
    assert state_after_open.last_blink_event is not None
    assert state_after_open.last_blink_event.is_intentional is True
    assert state_after_open.last_blink_event.blink_type == BlinkType.INTENTIONAL


def test_detector_prolonged_closure_rejection():
    """Verify that closing eyes for a prolonged duration (> 900ms) does NOT trigger intentional action."""
    config = BlinkConfig(
        ear_closed_threshold=0.18,
        ear_open_threshold=0.24,
        min_intentional_duration_ms=220.0,
        max_intentional_duration_ms=850.0,
        smoothing_alpha=1.0,
    )
    detector = IntentionalBlinkDetector(config=config)

    t = 100.0
    detector.update(create_face_result(openness=1.0), current_time=t)
    t += 0.033

    # Close eyes for 1000ms (1 second)
    t_start = t
    while (t - t_start) < 1.000:
        detector.update(create_face_result(openness=0.0), current_time=t)
        t += 0.030

    # Re-open
    state = detector.update(create_face_result(openness=1.0), current_time=t)

    assert state.total_intentional_blinks == 0
    assert state.total_prolonged_closures == 1
    assert state.is_intentional_blink_active is False
    assert state.last_blink_event.blink_type == BlinkType.PROLONGED_CLOSURE


def test_detector_debounce_prevents_duplicate_triggers():
    """Verify that debounce refractory period prevents consecutive double-triggers."""
    config = BlinkConfig(
        ear_closed_threshold=0.18,
        ear_open_threshold=0.24,
        min_intentional_duration_ms=220.0,
        max_intentional_duration_ms=850.0,
        debounce_time_ms=400.0,
        smoothing_alpha=1.0,
    )
    detector = IntentionalBlinkDetector(config=config)

    t = 100.0

    # First intentional blink (300ms)
    detector.update(create_face_result(openness=1.0), current_time=t)
    t += 0.033
    t_start = t
    while (t - t_start) < 0.300:
        detector.update(create_face_result(openness=0.0), current_time=t)
        t += 0.030
    state1 = detector.update(create_face_result(openness=1.0), current_time=t)
    assert state1.total_intentional_blinks == 1
    assert state1.in_debounce is True

    # Immediate second closure 100ms later (within 400ms debounce)
    t += 0.100
    t_start2 = t
    while (t - t_start2) < 0.300:
        detector.update(create_face_result(openness=0.0), current_time=t)
        t += 0.030
    state2 = detector.update(create_face_result(openness=1.0), current_time=t)

    # Should still only have 1 total intentional blink due to debounce protection
    assert state2.total_intentional_blinks == 1


def test_detector_absent_face_safety():
    """Verify that losing face tracking during eye closure resets safely without phantom blinks."""
    detector = IntentionalBlinkDetector()
    t = 100.0

    # Start closure
    detector.update(create_face_result(openness=0.0), current_time=t)
    t += 0.100

    # Face lost
    empty_face = FaceLandmarksResult(face_detected=False)
    state = detector.update(empty_face, current_time=t)

    assert state.is_closed is False
    assert state.total_intentional_blinks == 0
