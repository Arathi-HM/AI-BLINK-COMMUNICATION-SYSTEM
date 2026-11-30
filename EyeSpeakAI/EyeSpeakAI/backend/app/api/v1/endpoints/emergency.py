"""FastAPI Endpoints for Caregiver Emergency Management & Acknowledgement."""

from typing import Any, Dict, List

from fastapi import APIRouter, HTTPException, status

from app.emergency.manager import emergency_manager
from app.emergency.schemas import (
    EmergencyAcknowledgeRequest,
    EmergencyAlert,
    EmergencyType,
)

router = APIRouter()


@router.get("/active", response_model=List[Dict[str, Any]], summary="Get Active Emergency Alerts")
def get_active_emergency_alerts():
    """Retrieve list of unacknowledged emergency communication alerts."""
    alerts = emergency_manager.get_active_alerts()
    return [alert.__dict__ for alert in alerts]


@router.get("/history", response_model=List[Dict[str, Any]], summary="Get Emergency Event History")
def get_emergency_history():
    """Retrieve complete log of past emergency communication events."""
    history = emergency_manager.get_alert_history()
    return [h.__dict__ for h in history]


@router.post("/acknowledge/{alert_id}", summary="Acknowledge Emergency Alert")
def acknowledge_emergency_alert(
    alert_id: str,
    request: EmergencyAcknowledgeRequest = EmergencyAcknowledgeRequest(),
):
    """Caregiver acknowledges active patient emergency alert."""
    alert = emergency_manager.acknowledge_emergency(
        alert_id=alert_id,
        acknowledged_by=request.acknowledged_by,
    )
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Emergency alert with ID [{alert_id}] not found.",
        )

    return {
        "status": "acknowledged",
        "alert": alert.__dict__,
        "disclaimer": alert.disclaimer,
    }


@router.post("/trigger", summary="Trigger Emergency Selection")
def trigger_emergency_selection(
    emergency_type: EmergencyType = EmergencyType.EMERGENCY,
    message: str = "EMERGENCY! IMMEDIATE ASSISTANCE NEEDED!",
):
    """Trigger explicit patient emergency communication event."""
    alert = emergency_manager.trigger_emergency(
        emergency_type=emergency_type,
        message=message,
    )
    return {
        "status": "triggered",
        "alert": alert.__dict__,
        "disclaimer": alert.disclaimer,
    }
