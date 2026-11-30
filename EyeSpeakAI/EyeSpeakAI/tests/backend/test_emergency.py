"""Unit and integration tests for Emergency Communication mechanism and Caregiver Acknowledgement."""

import pytest
from fastapi.testclient import TestClient

from app.emergency import EmergencyManager, EmergencyType, emergency_manager
from app.main import app


def test_emergency_trigger_and_disclaimer():
    """Verify emergency selection trigger, timestamping, and explicit non-medical disclaimer."""
    em = EmergencyManager()
    alert = em.trigger_emergency(
        emergency_type=EmergencyType.EMERGENCY,
        message="EMERGENCY! IMMEDIATE ASSISTANCE NEEDED!",
        gaze_confidence=0.95,
        blink_confidence=0.92,
    )

    assert alert.alert_id.startswith("em-")
    assert alert.emergency_type == EmergencyType.EMERGENCY
    assert alert.acknowledged is False
    assert alert.timestamp > 0.0
    assert "Explicit patient communication event" in alert.disclaimer


def test_caregiver_acknowledgement_lifecycle():
    """Verify caregiver emergency acknowledgement lifecycle."""
    em = EmergencyManager()
    alert = em.trigger_emergency(
        emergency_type=EmergencyType.HELP,
        message="I need help immediately.",
    )

    assert len(em.get_active_alerts()) == 1

    # Caregiver acknowledges alert
    ack = em.acknowledge_emergency(alert.alert_id, acknowledged_by="Nurse Sarah")
    assert ack is not None
    assert ack.acknowledged is True
    assert ack.acknowledged_by == "Nurse Sarah"
    assert ack.acknowledged_at is not None
    assert len(em.get_active_alerts()) == 0


def test_emergency_rest_api_endpoints():
    """Verify FastAPI REST API emergency endpoints."""
    client = TestClient(app)

    # 1. Trigger emergency via REST API
    res_trig = client.post("/api/v1/emergency/trigger?emergency_type=EMERGENCY")
    assert res_trig.status_code == 200
    data_trig = res_trig.json()
    assert data_trig["status"] == "triggered"
    alert_id = data_trig["alert"]["alert_id"]

    # 2. Get active alerts
    res_act = client.get("/api/v1/emergency/active")
    assert res_act.status_code == 200
    active_list = res_act.json()
    assert any(a["alert_id"] == alert_id for a in active_list)

    # 3. Acknowledge alert via REST API
    res_ack = client.post(
        f"/api/v1/emergency/acknowledge/{alert_id}",
        json={"acknowledged_by": "Dr. Smith"},
    )
    assert res_ack.status_code == 200
    data_ack = res_ack.json()
    assert data_ack["status"] == "acknowledged"
    assert data_ack["alert"]["acknowledged_by"] == "Dr. Smith"
