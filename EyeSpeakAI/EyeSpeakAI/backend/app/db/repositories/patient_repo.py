"""Repository for Patient Profiles and Personalized Preferences."""

from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session

from app.db.repositories.base import BaseRepository
from app.models.patient import Patient
from app.models.preference import PatientPreference


class PatientRepository(BaseRepository[Patient]):
    """Data access layer for Patient entities."""

    def __init__(self):
        super().__init__(Patient)

    def get_by_code(self, db: Session, patient_code: str) -> Optional[Patient]:
        """Retrieve patient by unique code."""
        return db.query(Patient).filter(Patient.patient_code == patient_code).first()

    def get_by_email(self, db: Session, email: Optional[str]) -> Optional[Patient]:
        """Retrieve patient by case-insensitive normalized email."""
        if not email or not email.strip():
            return None
        from sqlalchemy import func
        clean_email = email.strip().lower()
        return db.query(Patient).filter(func.lower(Patient.email) == clean_email).first()

    def get_all(self, db: Session) -> List[Patient]:
        """Retrieve all active patients."""
        return db.query(Patient).filter(Patient.is_active == True).all()

    def create_patient_with_preferences(
        self,
        db: Session,
        patient_code: str,
        name: str,
        email: Optional[str] = None,
        age: Optional[int] = None,
        gender: Optional[str] = None,
        room_number: Optional[str] = None,
        notes: Optional[str] = None,
        caregiver_id: Optional[int] = None,
        pref_kwargs: Optional[Dict[str, Any]] = None,
    ) -> Patient:
        """Create new patient record with initialized personalized preferences."""
        clean_email = email.strip().lower() if email else None
        patient = Patient(
            patient_code=patient_code,
            name=name.strip() if name else "",
            email=clean_email,
            age=age,
            gender=gender,
            room_number=room_number,
            notes=notes,
            caregiver_id=caregiver_id,
        )
        db.add(patient)
        db.flush()

        # Initialize preferences
        pref_data = pref_kwargs or {}
        preference = PatientPreference(
            patient_id=patient.id,
            dwell_time_ms=pref_data.get("dwell_time_ms", 1200),
            blink_min_duration_ms=pref_data.get("blink_min_duration_ms", 220),
            blink_max_duration_ms=pref_data.get("blink_max_duration_ms", 850),
            ear_threshold=pref_data.get("ear_threshold", 0.21),
            high_contrast_theme=pref_data.get("high_contrast_theme", True),
            sound_chimes_enabled=pref_data.get("sound_chimes_enabled", True),
            tts_voice_rate=pref_data.get("tts_voice_rate", 165),
            tts_volume=pref_data.get("tts_volume", 0.95),
            preferred_category=pref_data.get("preferred_category", "NEEDS"),
        )
        db.add(preference)
        db.commit()
        db.refresh(patient)
        return patient


patient_repo = PatientRepository()
