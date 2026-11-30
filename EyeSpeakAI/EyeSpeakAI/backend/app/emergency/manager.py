"""Emergency Communication Manager handling explicit patient emergency events and caregiver acknowledgement.

IMPORTANT:
This module detects explicit patient communication selections only.
It does not claim to medically detect emergencies automatically.
"""

import asyncio
import logging
import time
from typing import Dict, List, Optional

from app.emergency.schemas import EmergencyAlert, EmergencyType
from app.tts import SpeechPriority, tts_manager
from app.websocket import ws_manager

logger = logging.getLogger("eyespeak.emergency")


class EmergencyManager:
    """Manages explicit patient emergency selections, WebSocket broadcasts, acoustic alerts, and caregiver acknowledgement."""

    def __init__(self):
        self._active_alerts: Dict[str, EmergencyAlert] = {}
        self._alert_history: List[EmergencyAlert] = []

    def trigger_emergency(
        self,
        emergency_type: EmergencyType = EmergencyType.EMERGENCY,
        message: str = "EMERGENCY! IMMEDIATE ASSISTANCE NEEDED!",
        gaze_confidence: float = 0.90,
        blink_confidence: float = 0.90,
        patient_id: str = "Patient #101",
    ) -> EmergencyAlert:
        """Process explicit patient emergency selection (Requires gaze + blink confirmation).

        Steps:
            1. Create EmergencyAlert record with precise timestamp.
            2. Store event in active and historical logs.
            3. Broadcast EMERGENCY_ALERT payload via WebSocket to caregiver dashboards.
            4. Dispatch high-priority emergency TTS speech alert.
        """
        now = time.time()
        alert_id = f"em-{int(now * 1000)}"

        alert = EmergencyAlert(
            alert_id=alert_id,
            patient_id=patient_id,
            emergency_type=emergency_type,
            message=message,
            timestamp=now,
            gaze_confidence=gaze_confidence,
            blink_confidence=blink_confidence,
            acknowledged=False,
        )

        self._active_alerts[alert_id] = alert
        self._alert_history.append(alert)

        logger.warning(
            "EXPLICIT EMERGENCY TRIGGERED [%s] by %s: '%s' (Gaze Conf: %.2f, Blink Conf: %.2f)",
            alert_id, patient_id, message, gaze_confidence, blink_confidence
        )

        # Broadcast EMERGENCY_ALERT to Caregiver Dashboards via WebSocket
        payload = {
            "type": "EMERGENCY_ALERT",
            "alert_id": alert_id,
            "patient_id": patient_id,
            "emergency_type": emergency_type.value,
            "message": message,
            "text": message,
            "item_label": emergency_type.value,
            "category": "EMERGENCY",
            "is_emergency": True,
            "timestamp": now,
            "time_str": time.strftime("%H:%M:%S", time.localtime(now)),
            "gaze_confidence": gaze_confidence,
            "blink_confidence": blink_confidence,
            "disclaimer": alert.disclaimer,
        }

        self._async_broadcast(payload)

        # High-priority acoustic TTS speech alert
        try:
            tts_manager.speak(message, priority=SpeechPriority.EMERGENCY, force=True)
        except Exception as e:
            logger.error("Failed to play emergency speech synthesis: %s", e)

        return alert

    def acknowledge_emergency(
        self,
        alert_id: str,
        acknowledged_by: str = "Caregiver",
    ) -> Optional[EmergencyAlert]:
        """Process caregiver emergency alert acknowledgement."""
        alert = self._active_alerts.get(alert_id)
        if not alert:
            # Look in history if already removed from active
            for h in self._alert_history:
                if h.alert_id == alert_id:
                    alert = h
                    break

        if not alert:
            logger.warning("Emergency acknowledgement requested for unknown alert_id [%s].", alert_id)
            return None

        now = time.time()
        alert.acknowledged = True
        alert.acknowledged_at = now
        alert.acknowledged_by = acknowledged_by

        if alert_id in self._active_alerts:
            del self._active_alerts[alert_id]

        response_time_s = now - alert.timestamp
        logger.info(
            "Emergency alert [%s] ACKNOWLEDGED by %s in %.1f seconds.",
            alert_id, acknowledged_by, response_time_s
        )

        # Broadcast EMERGENCY_ACKNOWLEDGED via WebSocket to all dashboards
        payload = {
            "type": "EMERGENCY_ACKNOWLEDGED",
            "alert_id": alert_id,
            "acknowledged_by": acknowledged_by,
            "acknowledged_at": now,
            "response_time_s": round(response_time_s, 1),
        }
        self._async_broadcast(payload)

        return alert

    def get_active_alerts(self) -> List[EmergencyAlert]:
        """Return list of current unacknowledged emergency alerts."""
        return list(self._active_alerts.values())

    def get_alert_history(self) -> List[EmergencyAlert]:
        """Return complete historical log of emergency events."""
        return list(self._alert_history)

    def _async_broadcast(self, payload: dict) -> None:
        """Schedule WebSocket broadcast onto event loop safely."""
        try:
            loop = asyncio.get_running_loop()
            asyncio.run_coroutine_threadsafe(ws_manager.broadcast_to_caregivers(payload), loop)
        except RuntimeError:
            # No running event loop in current thread -> use worker thread
            def _thread_broadcast():
                new_loop = asyncio.new_event_loop()
                asyncio.set_event_loop(new_loop)
                new_loop.run_until_complete(ws_manager.broadcast_to_caregivers(payload))
                new_loop.close()

            import threading
            t = threading.Thread(target=_thread_broadcast, daemon=True)
            t.start()


# Global singleton EmergencyManager instance
emergency_manager = EmergencyManager()
