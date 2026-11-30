from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.repositories import message_repo, patient_repo
from app.db.session import get_db
from app.models.patient import Patient
from app.tts import SpeechPriority, tts_manager
from app.websocket import ws_manager

router = APIRouter()
IST_TZ = timezone(timedelta(hours=5, minutes=30), "IST")


def format_ist_datetime(dt: Optional[datetime]) -> Tuple[str, str]:
    """Return the timestamp in India Standard Time for display."""
    if dt is None:
        dt = datetime.now(timezone.utc)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    dt_ist = dt.astimezone(IST_TZ)
    return dt_ist.strftime("%I:%M %p").lstrip("0"), dt_ist.strftime("%b %d, %Y")


class MessageSubmitRequest(BaseModel):
    """Payload for submitting a confirmed patient message."""

    patient_id: Optional[int] = None
    patient_code: Optional[str] = None
    patient_name: Optional[str] = None
    patient_email: Optional[str] = None
    raw_text: str
    spoken_text: str
    category: str = "NEEDS"
    trigger_type: str = "EYE GAZE + BLINK"
    is_emergency: bool = False
    speak_immediately: bool = False


class SpeakRequest(BaseModel):
    """Payload for direct text-to-speech requests."""

    text: str
    priority: int = 0
    force: bool = False


@router.get("", response_model=List[Dict[str, Any]], summary="Get Patient Message History")
def get_message_history(
    patient_id: Optional[int] = Query(default=None),
    patient_code: Optional[str] = Query(default=None),
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """Retrieve historical confirmed patient messages from local database."""
    messages = message_repo.get_patient_messages(db, patient_id=patient_id, patient_code=patient_code, limit=limit)
    res = []
    for m in messages:
        dt = m.created_at or datetime.now(timezone.utc)
        dt_ist = dt.astimezone(IST_TZ) if dt.tzinfo else dt.replace(tzinfo=timezone.utc).astimezone(IST_TZ)
        fmt_time, fmt_date = format_ist_datetime(dt)
        p_name = m.patient_name or (m.patient.name if m.patient else "Alex Morgan")
        p_email = m.patient_email or (m.patient.email if m.patient else "alexmorgan@gmail.com")
        p_code = m.patient_code or (m.patient.patient_code if m.patient else "P-101")
        res.append({
            "id": m.id,
            "patient_id": m.patient_id,
            "patient_name": p_name,
            "patient_email": p_email,
            "patient_code": p_code,
            "raw_text": m.raw_text,
            "spoken_text": m.spoken_text,
            "category": m.category,
            "trigger_type": m.trigger_type or "EYE GAZE + BLINK",
            "is_emergency": m.is_emergency,
            "is_delivered": m.is_delivered_to_caregiver,
            "spoken_by_tts": m.spoken_by_tts,
            "created_at": dt_ist.isoformat(),
            "formatted_time": fmt_time,
            "formatted_date": fmt_date,
        })
    return res


@router.post("", summary="Submit Confirmed Patient Message")
async def submit_patient_message(
    req: MessageSubmitRequest,
    db: Session = Depends(get_db),
):
    """Save confirmed message to database, broadcast to caregiver station via WebSocket, and speak aloud via TTS."""
    clean_raw = req.raw_text.strip()
    clean_spoken = req.spoken_text.strip()
    if not clean_raw and not clean_spoken:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message text cannot be empty.",
        )
    if not clean_raw:
        clean_raw = clean_spoken
    if not clean_spoken:
        clean_spoken = clean_raw

    # Resolve Patient
    patient = None
    if req.patient_id:
        patient = patient_repo.get(db, req.patient_id)
    if not patient and req.patient_code:
        patient = patient_repo.get_by_code(db, req.patient_code)
    if not patient and req.patient_email:
        patient = patient_repo.get_by_email(db, req.patient_email)
    if not patient:
        patient = patient_repo.get(db, 1) or db.query(Patient).first()

    p_id = patient.id if patient else (req.patient_id or 1)
    p_code = patient.patient_code if patient else (req.patient_code or "P-101")
    p_name = req.patient_name or (patient.name if patient else "Alex Morgan")
    p_email = req.patient_email or (patient.email if patient else "alexmorgan@gmail.com")

    # 1. Save to local database
    db_msg = message_repo.log_message(
        db=db,
        patient_id=p_id,
        raw_text=clean_raw,
        spoken_text=clean_spoken,
        category=req.category,
        trigger_type=req.trigger_type or "EYE GAZE + BLINK",
        is_emergency=req.is_emergency,
        is_delivered_to_caregiver=True,
        spoken_by_tts=req.speak_immediately,
        patient_name=p_name,
        patient_email=p_email,
        patient_code=p_code,
    )

    created_dt = db_msg.created_at or datetime.now(timezone.utc)
    created_dt_ist = created_dt.astimezone(IST_TZ) if created_dt.tzinfo else created_dt.replace(tzinfo=timezone.utc).astimezone(IST_TZ)
    fmt_time, fmt_date = format_ist_datetime(created_dt)

    # 2. Broadcast to Caregiver Station via WebSocket
    payload = {
        "type": "SELECTION_CONFIRMED" if not req.is_emergency else "EMERGENCY_ALERT",
        "id": db_msg.id,
        "patient_id": p_id,
        "patient_code": p_code,
        "patient_name": p_name,
        "patient_email": p_email,
        "item_label": clean_raw,
        "raw_text": clean_raw,
        "text": clean_spoken,
        "spoken_text": clean_spoken,
        "category": req.category,
        "trigger_type": req.trigger_type or "EYE GAZE + BLINK",
        "is_emergency": req.is_emergency,
        "spoken_by_tts": req.speak_immediately,
        "timestamp": created_dt_ist.isoformat(),
        "formatted_time": fmt_time,
        "formatted_date": fmt_date,
    }
    await ws_manager.broadcast_to_caregivers(payload)

    # 3. Speak via Text-to-Speech if requested
    if req.speak_immediately:
        priority = SpeechPriority.EMERGENCY if req.is_emergency else SpeechPriority.NORMAL
        tts_manager.speak(clean_spoken, priority=priority)

    return {
        "status": "submitted",
        "message_id": db_msg.id,
        "patient_id": p_id,
        "patient_name": p_name,
        "patient_email": p_email,
        "patient_code": p_code,
        "raw_text": db_msg.raw_text,
        "spoken_text": db_msg.spoken_text,
        "category": db_msg.category,
        "trigger_type": db_msg.trigger_type,
        "formatted_time": fmt_time,
        "formatted_date": fmt_date,
    }


@router.post("/speak", summary="Speak Arbitrary Text via TTS")
def speak_text(req: SpeakRequest):
    """Synthesize and speak text via local offline Text-to-Speech engine."""
    clean_text = req.text.strip()
    if not clean_text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Speech text cannot be empty.",
        )

    priority = SpeechPriority.EMERGENCY if req.priority >= 10 else SpeechPriority.NORMAL
    accepted = tts_manager.speak(clean_text, priority=priority, force=req.force)

    return {
        "status": "queued" if accepted else "suppressed_duplicate",
        "text": clean_text,
        "accepted": accepted,
    }


class PredictRequest(BaseModel):
    """Payload for requesting AI word/phrase predictions."""

    current_text: str = ""
    category: Optional[str] = "NEEDS"
    patient_id: int = 1


@router.post("/predict", summary="Get Context-Aware AI Predictions")
def predict_suggestions(req: PredictRequest):
    """Generate intelligent context-aware word and phrase suggestions."""
    from app.prediction import PredictionContext, PredictionService
    service = PredictionService()
    ctx = PredictionContext(
        current_text=req.current_text,
        category=req.category or "NEEDS",
    )
    res = service.get_suggestions(ctx)
    return {
        "suggestions": [
            {
                "text": s.text,
                "spoken_text": s.spoken_text,
                "confidence": s.confidence,
                "category": s.category,
            }
            for s in res.suggestions
        ],
        "provider_used": res.provider_used,
        "latency_ms": res.latency_ms,
        "fallback_used": res.fallback_used,
    }

