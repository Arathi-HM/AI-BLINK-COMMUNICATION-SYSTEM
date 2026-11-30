"""SQLAlchemy Models Registry for EyeSpeakAI."""

from app.models.analytics import Analytics
from app.models.blink_event import BlinkEvent
from app.models.calibration import Calibration
from app.models.caregiver import Caregiver
from app.models.email_otp import EmailOtp
from app.models.emergency_event import EmergencyEvent
from app.models.gaze_event import GazeEvent
from app.models.message import CommunicationMessage
from app.models.patient import Patient
from app.models.preference import PatientPreference
from app.models.session import Session
from app.models.user import User

__all__ = [
    "User",
    "EmailOtp",
    "Patient",
    "Caregiver",
    "Calibration",
    "BlinkEvent",
    "GazeEvent",
    "CommunicationMessage",
    "EmergencyEvent",
    "PatientPreference",
    "Session",
    "Analytics",
]
