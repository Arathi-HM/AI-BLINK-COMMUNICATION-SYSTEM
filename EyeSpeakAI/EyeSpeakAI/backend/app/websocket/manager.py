"""WebSocket Connection Manager for Real-Time Patient Telemetry & Caregiver Dispatch."""

import json
import logging
from typing import Any, Dict, List, Set

from fastapi import WebSocket, WebSocketDisconnect

logger = logging.getLogger("eyespeak.websocket")


class ConnectionManager:
    """Manages WebSocket connections and broadcasts patient telemetry to caregiver dashboards."""

    def __init__(self):
        self.active_caregivers: Set[WebSocket] = set()
        self.active_patients: Set[WebSocket] = set()
        self.message_history: List[Dict[str, Any]] = []
        self.max_history_length: int = 100

    async def connect_caregiver(self, websocket: WebSocket) -> None:
        """Register a caregiver dashboard WebSocket connection."""
        await websocket.accept()
        self.active_caregivers.add(websocket)
        logger.info("Caregiver dashboard connected. Total active caregivers: %d", len(self.active_caregivers))

        # Send initial state snapshot and recent message history
        init_payload = {
            "type": "INITIAL_STATE",
            "history": self.message_history[-20:],
            "active_caregivers_count": len(self.active_caregivers),
            "status": "connected",
        }
        await websocket.send_text(json.dumps(init_payload))

    async def connect_patient(self, websocket: WebSocket) -> None:
        """Register a patient device WebSocket connection."""
        await websocket.accept()
        self.active_patients.add(websocket)
        logger.info("Patient tracking node connected. Total active patients: %d", len(self.active_patients))

    def disconnect_caregiver(self, websocket: WebSocket) -> None:
        """Remove a disconnected caregiver WebSocket."""
        self.active_caregivers.discard(websocket)
        logger.info("Caregiver disconnected. Remaining caregivers: %d", len(self.active_caregivers))

    def disconnect_patient(self, websocket: WebSocket) -> None:
        """Remove a disconnected patient WebSocket."""
        self.active_patients.discard(websocket)
        logger.info("Patient node disconnected. Remaining patients: %d", len(self.active_patients))

    async def broadcast_to_caregivers(self, payload: Dict[str, Any]) -> None:
        """Broadcast real-time telemetry or message selection event to all connected caregiver dashboards."""
        # Store selection events in history buffer
        if payload.get("type") in ("SELECTION_CONFIRMED", "EMERGENCY_ALERT"):
            self.message_history.append(payload)
            if len(self.message_history) > self.max_history_length:
                self.message_history.pop(0)

        message_json = json.dumps(payload)
        disconnected: List[WebSocket] = []

        for caregiver_ws in list(self.active_caregivers):
            try:
                await caregiver_ws.send_text(message_json)
            except Exception as e:
                logger.warning("Error broadcasting to caregiver WebSocket: %s", e)
                disconnected.append(caregiver_ws)

        for ws in disconnected:
            self.disconnect_caregiver(ws)


# Global singleton manager instance
ws_manager = ConnectionManager()
