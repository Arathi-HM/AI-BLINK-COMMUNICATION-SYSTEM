"""Unit and integration tests for Hand Gesture Detection Subsystem and REST API."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.vision.gesture_detector import (
    GestureType,
    HandGestureDetector,
    HandLandmarkPoint,
    gesture_detector,
)


def test_hand_gesture_detector_absent_hand():
    """Verify empty/absent landmarks return GestureType.NONE cleanly."""
    detector = HandGestureDetector()
    res = detector.detect_gesture([])
    assert res.is_detected is False
    assert res.gesture == GestureType.NONE
    assert res.spoken_text == ""


def test_hand_gesture_mappings_completeness():
    """Verify all gesture mappings possess label, spoken_text, and category."""
    detector = HandGestureDetector()
    for g_enum, mapping in detector.GESTURE_MAPPINGS.items():
        assert "label" in mapping
        assert "spoken_text" in mapping
        assert "category" in mapping
        assert len(mapping["spoken_text"]) > 0


@pytest.fixture(autouse=True)
def setup_db():
    """Ensure database tables and demo patient records are initialized prior to API tests."""
    from app.db.init_db import setup_database
    setup_database()


def test_gesture_rest_api_simulate_and_active():
    """Verify gesture simulation endpoint saves message and updates active state."""
    client = TestClient(app)

    # 1. Simulate THUMBS_UP gesture
    res_sim = client.post(
        "/api/v1/gestures/simulate",
        json={"gesture": "THUMBS_UP", "patient_id": 1, "speak": False},
    )
    assert res_sim.status_code == 200
    data_sim = res_sim.json()
    assert data_sim["status"] == "recognized"
    assert data_sim["gesture"] == "THUMBS_UP"
    assert data_sim["label"] == "Yes"
    assert data_sim["spoken_text"] == "Yes, I agree."

    # 2. Get active gesture state
    res_act = client.get("/api/v1/gestures/active")
    assert res_act.status_code == 200
    data_act = res_act.json()
    assert data_act["gesture"] == "THUMBS_UP"
    assert data_act["is_detected"] is True
