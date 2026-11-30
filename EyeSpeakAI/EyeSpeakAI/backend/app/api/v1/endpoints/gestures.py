"""FastAPI REST Endpoints for Hand Gesture Recognition & Patient Communication Mapping."""

from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.repositories import message_repo
from app.db.session import get_db
from app.tts import SpeechPriority, tts_manager
from app.vision.gesture_detector import GestureResult, GestureType, gesture_detector
from app.websocket import ws_manager

router = APIRouter()

# Memory cache for current gesture state
_current_gesture_state: Dict[str, Any] = {
    "gesture": GestureType.NONE.value,
    "confidence": 0.0,
    "is_detected": False,
    "label": "None",
    "spoken_text": "",
    "category": "NONE",
    "timestamp": 0.0,
}


class GestureSimulateRequest(BaseModel):
    """Payload to simulate a recognized hand gesture."""

    gesture: str = "THUMBS_UP"  # THUMBS_UP, THUMBS_DOWN, OPEN_PALM, POINTING, CLOSED_FIST, OK_SIGN, VICTORY_PEACE
    patient_id: int = 1
    speak: bool = True


@router.get("/active", response_model=Dict[str, Any], summary="Get Current Active Gesture")
def get_active_gesture():
    """Retrieve the most recently recognized hand gesture and mapped message."""
    return _current_gesture_state


@router.post("/simulate", summary="Simulate Hand Gesture Selection")
async def simulate_gesture(
    req: GestureSimulateRequest,
    db: Session = Depends(get_db),
):
    """Simulate a hand gesture recognition event, saving message to database and broadcasting to caregiver station."""
    try:
        g_enum = GestureType(req.gesture.upper())
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid gesture name [{req.gesture}]. Supported: {[g.value for g in GestureType]}",
        )

    mapping = gesture_detector.GESTURE_MAPPINGS.get(
        g_enum,
        {"label": "None", "spoken_text": "", "category": "NONE"},
    )

    if g_enum == GestureType.NONE:
        return {"status": "none", "gesture": "NONE"}

    is_emergency = (g_enum == GestureType.CLOSED_FIST)

    # 1. Save message to database
    db_msg = message_repo.log_message(
        db=db,
        patient_id=req.patient_id,
        raw_text=mapping["label"],
        spoken_text=mapping["spoken_text"],
        category=mapping["category"],
        trigger_type="hand_gesture",
        is_emergency=is_emergency,
        is_delivered_to_caregiver=True,
        spoken_by_tts=req.speak,
    )

    # 2. Broadcast via WebSocket
    payload = {
        "type": "GESTURE_CONFIRMED" if not is_emergency else "EMERGENCY_ALERT",
        "gesture": g_enum.value,
        "item_label": mapping["label"],
        "text": mapping["spoken_text"],
        "spoken_text": mapping["spoken_text"],
        "category": mapping["category"],
        "trigger_type": "hand_gesture",
        "is_emergency": is_emergency,
        "patient_id": req.patient_id,
        "timestamp": db_msg.created_at.isoformat() if db_msg.created_at else "",
    }
    await ws_manager.broadcast_to_caregivers(payload)

    # 3. Speak via TTS
    if req.speak and mapping["spoken_text"]:
        priority = SpeechPriority.EMERGENCY if is_emergency else SpeechPriority.NORMAL
        tts_manager.speak(mapping["spoken_text"], priority=priority)

    # Update active gesture state
    _current_gesture_state.update({
        "gesture": g_enum.value,
        "confidence": 0.95,
        "is_detected": True,
        "label": mapping["label"],
        "spoken_text": mapping["spoken_text"],
        "category": mapping["category"],
    })

    return {
        "status": "recognized",
        "gesture": g_enum.value,
        "label": mapping["label"],
        "spoken_text": mapping["spoken_text"],
        "category": mapping["category"],
        "message_id": db_msg.id,
    }
