"""FastAPI REST Endpoints for Patient Profile & Assistive Preferences."""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.repositories import patient_repo
from app.db.session import get_db
from app.models.preference import PatientPreference
from app.tts import SpeechPriority, tts_manager

router = APIRouter()


class PreferencesUpdateRequest(BaseModel):
    """Payload to update patient assistive timing and TTS preferences."""

    dwell_time_ms: Optional[int] = None
    blink_min_duration_ms: Optional[int] = None
    blink_max_duration_ms: Optional[int] = None
    ear_threshold: Optional[float] = None
    high_contrast_theme: Optional[bool] = None
    tts_voice_rate: Optional[int] = None
    tts_volume: Optional[float] = None
    preferred_category: Optional[str] = None


@router.get("/all", response_model=List[Dict[str, Any]], summary="List All Active Patients")
def get_all_patients(db: Session = Depends(get_db)):
    """Retrieve all active patients for caregiver selection and monitoring."""
    from app.models.message import CommunicationMessage
    from app.models.user import User

    # Ensure registered PATIENT users have a matching Patient record
    patient_users = db.query(User).filter(User.role == "PATIENT").all()
    for u in patient_users:
        existing = db.query(patient_repo.model).filter(
            (patient_repo.model.email == u.email) |
            (patient_repo.model.patient_code == (u.identifier_code or f"P-{u.id}"))
        ).first()
        if not existing:
            patient_repo.create_patient_with_preferences(
                db=db,
                patient_code=u.identifier_code or f"P-{u.id}",
                name=u.name,
                email=u.email,
                room_number="Room 402",
                notes="Patient profile synced from user registration.",
            )
        else:
            if not existing.email and u.email:
                existing.email = u.email
            if existing.name != u.name and u.name:
                existing.name = u.name
            db.commit()

    patients = db.query(patient_repo.model).order_by(patient_repo.model.id.asc()).all()
    result = []
    for p in patients:
        msg_count = db.query(CommunicationMessage).filter(CommunicationMessage.patient_id == p.id).count()
        last_msg = (
            db.query(CommunicationMessage)
            .filter(CommunicationMessage.patient_id == p.id)
            .order_by(CommunicationMessage.id.desc())
            .first()
        )
        result.append({
            "id": p.id,
            "patient_code": p.patient_code,
            "name": p.name,
            "email": p.email or "patient@eyespeak.local",
            "age": p.age,
            "gender": p.gender or "Not Specified",
            "room_number": p.room_number or "Room 402",
            "notes": p.notes,
            "is_active": p.is_active,
            "total_messages": msg_count,
            "last_message": last_msg.spoken_text if last_msg else None,
            "last_message_time": last_msg.created_at.isoformat() if (last_msg and last_msg.created_at) else None,
        })
    return result


@router.get("/profile", response_model=Dict[str, Any], summary="Get Patient Profile")
def get_patient_profile(
    patient_code: str = "P-101",
    db: Session = Depends(get_db),
):
    """Retrieve patient demographic details and personalized preferences."""
    patient = patient_repo.get_by_code(db, patient_code=patient_code)
    if not patient:
        patient = patient_repo.get(db, 1)

    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found.")

    pref = patient.preferences
    return {
        "id": patient.id,
        "patient_code": patient.patient_code,
        "name": patient.name,
        "email": patient.email or "patient@eyespeak.local",
        "age": patient.age,
        "gender": patient.gender or "Not Specified",
        "room_number": patient.room_number or "Room 402",
        "notes": patient.notes,
        "caregiver_name": patient.caregiver.name if patient.caregiver else "Default Staff",
        "preferences": {
            "dwell_time_ms": pref.dwell_time_ms if pref else 1200,
            "blink_min_duration_ms": pref.blink_min_duration_ms if pref else 220,
            "blink_max_duration_ms": pref.blink_max_duration_ms if pref else 850,
            "ear_threshold": pref.ear_threshold if pref else 0.21,
            "high_contrast_theme": pref.high_contrast_theme if pref else True,
            "tts_voice_rate": pref.tts_voice_rate if pref else 165,
            "tts_volume": pref.tts_volume if pref else 0.95,
            "preferred_category": pref.preferred_category if pref else "NEEDS",
        },
    }


@router.put("/preferences", summary="Update Patient Assistive Preferences")
def update_patient_preferences(
    req: PreferencesUpdateRequest,
    patient_code: str = "P-101",
    db: Session = Depends(get_db),
):
    """Update patient dwell timing, gaze EAR threshold, and TTS voice settings."""
    patient = patient_repo.get_by_code(db, patient_code=patient_code)
    if not patient or not patient.preferences:
        raise HTTPException(status_code=404, detail="Patient or preferences record not found.")

    pref = patient.preferences
    if req.dwell_time_ms is not None:
        pref.dwell_time_ms = req.dwell_time_ms
    if req.blink_min_duration_ms is not None:
        pref.blink_min_duration_ms = req.blink_min_duration_ms
    if req.blink_max_duration_ms is not None:
        pref.blink_max_duration_ms = req.blink_max_duration_ms
    if req.ear_threshold is not None:
        pref.ear_threshold = req.ear_threshold
    if req.high_contrast_theme is not None:
        pref.high_contrast_theme = req.high_contrast_theme
    if req.tts_voice_rate is not None:
        pref.tts_voice_rate = req.tts_voice_rate
    if req.tts_volume is not None:
        pref.tts_volume = req.tts_volume
    if req.preferred_category is not None:
        pref.preferred_category = req.preferred_category

    db.commit()
    db.refresh(pref)

    return {
        "status": "updated",
        "preferences": {
            "dwell_time_ms": pref.dwell_time_ms,
            "blink_min_duration_ms": pref.blink_min_duration_ms,
            "blink_max_duration_ms": pref.blink_max_duration_ms,
            "ear_threshold": pref.ear_threshold,
            "high_contrast_theme": pref.high_contrast_theme,
            "tts_voice_rate": pref.tts_voice_rate,
            "tts_volume": pref.tts_volume,
            "preferred_category": pref.preferred_category,
        },
    }


class PatientSpeakRequest(BaseModel):
    """Payload for patient speech synthesis request."""

    message: Optional[str] = None
    text: Optional[str] = None
    timestamp: Optional[str] = None
    force: bool = False


@router.post("/speak", summary="Patient Speech Synthesis")
def patient_speak(req: PatientSpeakRequest):
    """Speak text using the local Text-to-Speech engine."""
    spoken_text = (req.message or req.text or "").strip()
    if not spoken_text:
        return {"status": "ignored", "detail": "Empty message."}

    accepted = tts_manager.speak(spoken_text, priority=SpeechPriority.NORMAL, force=req.force)
    return {
        "status": "queued" if accepted else "suppressed",
        "message": spoken_text,
        "accepted": accepted,
    }

