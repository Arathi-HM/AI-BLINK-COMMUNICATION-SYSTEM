"""Integration tests for Messages, Camera, and Patient REST API endpoints."""

from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from app.api.v1.endpoints.messages import format_ist_datetime
from app.db.init_db import setup_database
from app.main import app


@pytest.fixture(autouse=True)
def setup_db():
    """Ensure database tables and demo patient records are initialized prior to API tests."""
    setup_database()


def test_messages_api_submit_and_history():
    """Verify submitting a confirmed message and fetching database history."""
    client = TestClient(app)

    # 1. Submit message
    res_sub = client.post(
        "/api/v1/messages",
        json={
            "patient_id": 1,
            "raw_text": "Water",
            "spoken_text": "I need water.",
            "category": "NEEDS",
            "trigger_type": "dwell_blink",
            "speak_immediately": False,
        },
    )
    assert res_sub.status_code == 200
    data_sub = res_sub.json()
    assert data_sub["status"] == "submitted"

    # 2. Fetch history
    res_hist = client.get("/api/v1/messages?patient_id=1")
    assert res_hist.status_code == 200
    history = res_hist.json()
    assert any(m["raw_text"] == "Water" for m in history)


def test_messages_speak_endpoint():
    """Verify direct TTS speech API endpoint."""
    client = TestClient(app)
    res = client.post(
        "/api/v1/messages/speak",
        json={"text": "Testing speech synthesis API.", "priority": 0},
    )
    assert res.status_code == 200
    assert "status" in res.json()


def test_format_ist_datetime_converts_to_indian_standard_time():
    """Verify historical timestamps are rendered in IST instead of raw UTC."""
    fmt_time, fmt_date = format_ist_datetime(datetime(2024, 1, 1, 11, 1, tzinfo=timezone.utc))
    assert fmt_time == "4:31 PM"
    assert fmt_date == "Jan 01, 2024"


def test_patient_profile_returns_none_age_when_unspecified():
    """Verify unspecified patient ages are preserved as None instead of defaulting to 34."""
    client = TestClient(app)
    res = client.get("/api/v1/patient/profile?patient_code=P-101")
    assert res.status_code == 200
    assert res.json()["age"] is None


def test_camera_status_endpoint():
    """Verify camera hardware status endpoint."""
    client = TestClient(app)
    res = client.get("/api/v1/camera/status")
    assert res.status_code == 200
    data = res.json()
    assert "status" in data
    assert "resolution" in data


def test_patient_profile_and_preferences_endpoints():
    """Verify patient profile lookup and preferences update endpoints."""
    client = TestClient(app)

    # 1. Get profile
    res_prof = client.get("/api/v1/patient/profile?patient_code=P-101")
    assert res_prof.status_code == 200
    data_prof = res_prof.json()
    assert data_prof["patient_code"] == "P-101"

    # 2. Update preferences
    res_upd = client.put(
        "/api/v1/patient/preferences?patient_code=P-101",
        json={"dwell_time_ms": 1300, "tts_voice_rate": 170},
    )
    assert res_upd.status_code == 200
    data_upd = res_upd.json()
    assert data_upd["preferences"]["dwell_time_ms"] == 1300
    assert data_upd["preferences"]["tts_voice_rate"] == 170
