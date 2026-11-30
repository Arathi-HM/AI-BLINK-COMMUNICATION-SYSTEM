"""Unit and integration tests for Caregiver Dashboard endpoint and WebSocket telemetry broadcast."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.websocket import ws_manager


def test_caregiver_dashboard_endpoint():
    """Verify GET /caregiver endpoint serves the Caregiver Dashboard SPA."""
    client = TestClient(app)
    response = client.get("/caregiver")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "EyeSpeakAI Caregiver Station" in response.text


def test_websocket_caregiver_connection_and_broadcast():
    """Verify WebSocket connection lifecycle and real-time patient message broadcast to caregiver."""
    client = TestClient(app)

    # 1. Connect Caregiver WebSocket client
    with client.websocket_connect("/ws/telemetry?role=caregiver") as caregiver_ws:
        # Receive initial state payload
        init_data = caregiver_ws.receive_json()
        assert init_data["type"] == "INITIAL_STATE"
        assert init_data["status"] == "connected"

        # 2. Simulate Patient confirming a selection and broadcasting event
        event_payload = {
            "type": "SELECTION_CONFIRMED",
            "item_label": "Water",
            "text": "I would like some water to drink, please.",
            "category": "NEEDS",
            "is_emergency": False,
            "timestamp": 1234567890.0,
        }

        # Send selection event to caregiver
        caregiver_ws.send_json(event_payload)

        # Receive broadcasted selection event
        broadcast_data = caregiver_ws.receive_json()
        assert broadcast_data["type"] == "SELECTION_CONFIRMED"
        assert broadcast_data["item_label"] == "Water"
        assert "water to drink" in broadcast_data["text"]


def test_websocket_emergency_alert_broadcast():
    """Verify immediate broadcast of high-priority emergency alert."""
    client = TestClient(app)

    with client.websocket_connect("/ws/telemetry?role=caregiver") as caregiver_ws:
        # Consume initial state
        caregiver_ws.receive_json()

        emergency_event = {
            "type": "EMERGENCY_ALERT",
            "item_label": "EMERGENCY",
            "text": "EMERGENCY! IMMEDIATE ASSISTANCE NEEDED!",
            "category": "EMERGENCY",
            "is_emergency": True,
            "timestamp": 1234567895.0,
        }

        caregiver_ws.send_json(emergency_event)
        received = caregiver_ws.receive_json()

        assert received["type"] == "EMERGENCY_ALERT"
        assert received["is_emergency"] is True
        assert "EMERGENCY!" in received["text"]
