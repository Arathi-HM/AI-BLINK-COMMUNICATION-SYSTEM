"""Repositories for EyeSpeakAI database access."""

from app.db.repositories.analytics_repo import AnalyticsRepository, analytics_repo
from app.db.repositories.base import BaseRepository
from app.db.repositories.calibration_repo import (
    CalibrationRepository,
    calibration_repo,
)
from app.db.repositories.caregiver_repo import (
    CaregiverRepository,
    caregiver_repo,
)
from app.db.repositories.emergency_repo import (
    EmergencyRepository,
    emergency_repo,
)
from app.db.repositories.message_repo import MessageRepository, message_repo
from app.db.repositories.patient_repo import PatientRepository, patient_repo
from app.db.repositories.session_repo import SessionRepository, session_repo
from app.db.repositories.user_repo import UserRepository, user_repo

__all__ = [
    "BaseRepository",
    "UserRepository",
    "user_repo",
    "PatientRepository",
    "patient_repo",
    "CaregiverRepository",
    "caregiver_repo",
    "CalibrationRepository",
    "calibration_repo",
    "SessionRepository",
    "session_repo",
    "MessageRepository",
    "message_repo",
    "EmergencyRepository",
    "emergency_repo",
    "AnalyticsRepository",
    "analytics_repo",
]
