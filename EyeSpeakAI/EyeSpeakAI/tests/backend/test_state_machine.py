"""Unit tests for the 7-State Selection State Machine."""

import pytest
from app.blink.schemas import BlinkEvent, BlinkType
from app.board.config import BoardConfig, get_default_board_items
from app.board.schemas import BoardCategory, BoardState
from app.board.state_machine import SelectionStateMachine
from app.gaze.estimator import FixationState, GazeTelemetry


def create_mock_gaze(
    norm_x: float = 0.20,
    norm_y: float = 0.45,
    confidence: float = 0.95,
    is_valid: bool = True,
) -> GazeTelemetry:
    """Create a mock GazeTelemetry packet positioned on the top-left card (Water)."""
    return GazeTelemetry(
        norm_x=norm_x,
        norm_y=norm_y,
        screen_x=int(norm_x * 1280),
        screen_y=int(norm_y * 720),
        confidence=confidence,
        is_valid=is_valid,
        fixation_state=FixationState.FIXATED if is_valid else FixationState.LOST,
    )


def create_mock_blink(confidence: float = 0.90, is_intentional: bool = True) -> BlinkEvent:
    """Create a mock intentional BlinkEvent."""
    return BlinkEvent(
        blink_type=BlinkType.INTENTIONAL if is_intentional else BlinkType.INVOLUNTARY,
        duration_ms=350.0,
        confidence=confidence,
        timestamp=100.0,
        peak_closed_ear=0.12,
        left_ear=0.12,
        right_ear=0.12,
        is_intentional=is_intentional,
    )


def test_state_machine_full_lifecycle():
    """Verify complete lifecycle: IDLE -> GAZING -> DWELLING -> READY -> BLINK_CONFIRMATION -> SELECTED -> IDLE."""
    config = BoardConfig(
        dwell_time_s=0.50,
        ready_timeout_s=2.00,
        selection_hold_s=0.20,
        post_selection_debounce_s=0.30,
    )
    sm = SelectionStateMachine(config=config)

    # Top-left card (Water: min_x ~0.06, max_x ~0.33, min_y ~0.32, max_y ~0.57)
    gaze_on_water = create_mock_gaze(norm_x=0.20, norm_y=0.45)
    t = 10.0

    # 1. Initially IDLE
    assert sm.state == BoardState.IDLE

    # 2. Gaze enters item -> GAZING
    telem = sm.update(gaze_on_water, current_time=t)
    assert telem.state == BoardState.GAZING
    assert sm.active_item is not None
    assert sm.active_item.label == "Water"

    # 3. Next step on same item -> DWELLING
    t += 0.10
    telem = sm.update(gaze_on_water, current_time=t)
    assert telem.state == BoardState.DWELLING
    assert 0.0 < telem.dwell_progress < 1.0

    # 4. Gaze dwells until 0.50s elapsed -> READY
    t += 0.45  # total elapsed = 0.55s >= 0.50s
    telem = sm.update(gaze_on_water, current_time=t)
    assert telem.state == BoardState.READY
    assert telem.dwell_progress == 1.0

    # 5. Intentional Blink while in READY -> BLINK_CONFIRMATION -> SELECTED
    blink = create_mock_blink(confidence=0.92, is_intentional=True)
    t += 0.10
    telem = sm.update(gaze_on_water, blink_event=blink, current_time=t)
    assert telem.state == BoardState.SELECTED
    assert "water" in sm.composed_message.lower()
    assert sm.last_selection_event is not None
    assert sm.last_selection_event.item_label == "Water"

    # 6. After selection hold time (0.20s), returns to IDLE
    t += 0.25
    telem = sm.update(gaze_on_water, current_time=t)
    assert telem.state == BoardState.IDLE


def test_no_selection_from_gaze_alone():
    """Verify that gaze dwelling ALONE never commits selection without a blink confirmation."""
    config = BoardConfig(dwell_time_s=0.30, ready_timeout_s=2.00)
    sm = SelectionStateMachine(config=config)
    gaze = create_mock_gaze(norm_x=0.20, norm_y=0.45)
    t = 10.0

    # Dwell for 1.0 second (well past 0.30s dwell threshold)
    for _ in range(10):
        telem = sm.update(gaze, current_time=t)
        t += 0.10

    # State must be READY, NEVER SELECTED
    assert telem.state == BoardState.READY
    assert sm.composed_message == ""
    assert sm.last_selection_event is None


def test_premature_blink_ignored_during_dwell():
    """Verify that a blink during DWELLING (before READY is reached) does NOT trigger selection."""
    config = BoardConfig(dwell_time_s=1.00)
    sm = SelectionStateMachine(config=config)
    gaze = create_mock_gaze(norm_x=0.20, norm_y=0.45)
    blink = create_mock_blink(confidence=0.95, is_intentional=True)
    t = 10.0

    # Frame 1: GAZING
    sm.update(gaze, current_time=t)
    t += 0.10
    # Frame 2: DWELLING (elapsed 0.10s < 1.0s dwell threshold)
    telem = sm.update(gaze, blink_event=blink, current_time=t)

    assert telem.state == BoardState.DWELLING
    assert sm.composed_message == ""
    assert sm.last_selection_event is None


def test_gaze_exit_resets_dwell_timer():
    """Verify that looking away resets the dwell progress immediately."""
    config = BoardConfig(dwell_time_s=0.50)
    sm = SelectionStateMachine(config=config)
    gaze_on_card = create_mock_gaze(norm_x=0.20, norm_y=0.45)
    gaze_off_card = create_mock_gaze(norm_x=0.01, norm_y=0.01)  # Empty corner
    t = 10.0

    # Start dwelling for 0.30s
    sm.update(gaze_on_card, current_time=t)
    t += 0.30
    telem = sm.update(gaze_on_card, current_time=t)
    assert telem.state == BoardState.DWELLING
    assert telem.dwell_progress > 0.0

    # Look away
    t += 0.05
    telem = sm.update(gaze_off_card, current_time=t)
    assert telem.state == BoardState.IDLE
    assert telem.dwell_progress == 0.0
    assert sm.active_item is None


def test_ready_timeout_reverts_state():
    """Verify that if patient does not blink during READY window, state reverts gracefully."""
    config = BoardConfig(dwell_time_s=0.20, ready_timeout_s=0.50)
    sm = SelectionStateMachine(config=config)
    gaze = create_mock_gaze(norm_x=0.20, norm_y=0.45)
    t = 10.0

    # Reach READY
    sm.update(gaze, current_time=t)
    t += 0.25
    telem = sm.update(gaze, current_time=t)
    assert telem.state == BoardState.READY

    # Patient does not blink and ready_timeout (0.50s) elapses
    t += 0.55
    telem = sm.update(gaze, current_time=t)
    assert telem.state == BoardState.GAZING
    assert sm.composed_message == ""


def test_debounce_prevents_duplicate_selection():
    """Verify refractory debounce window prevents immediate consecutive selections."""
    config = BoardConfig(
        dwell_time_s=0.10,
        ready_timeout_s=1.00,
        selection_hold_s=0.10,
        post_selection_debounce_s=0.50,
    )
    sm = SelectionStateMachine(config=config)
    gaze = create_mock_gaze(norm_x=0.20, norm_y=0.45)
    blink = create_mock_blink(confidence=0.95)
    t = 10.0

    # 1. First selection
    sm.update(gaze, current_time=t)
    t += 0.15
    sm.update(gaze, current_time=t)  # READY
    t += 0.05
    sm.update(gaze, blink_event=blink, current_time=t)  # SELECTED
    assert sm.state == BoardState.SELECTED

    # 2. Hold time passes (0.10s), but still in debounce (0.50s)
    t += 0.15
    telem = sm.update(gaze, current_time=t)
    assert telem.state == BoardState.IDLE

    # Even if blink arrives during debounce, it is suppressed
    t += 0.10
    telem = sm.update(gaze, blink_event=blink, current_time=t)
    assert telem.state == BoardState.IDLE
    assert telem.dwell_progress == 0.0


def test_lost_face_transitions_to_error():
    """Verify that when face or gaze is lost, state transitions to ERROR safely."""
    sm = SelectionStateMachine()
    lost_gaze = create_mock_gaze(is_valid=False)
    telem = sm.update(lost_gaze)

    assert telem.state == BoardState.ERROR
    assert telem.active_item is None
    assert telem.dwell_progress == 0.0
