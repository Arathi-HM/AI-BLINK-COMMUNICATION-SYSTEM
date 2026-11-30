"""Data schemas for Emergency Communication Subsystem.

Disclaimer:
This module detects explicit patient communication events only.
It does not medically detect emergencies automatically.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class EmergencyType(str, Enum):
    """Explicit patient emergency communication types."""

    EMERGENCY = "EMERGENCY"
    HELP = "HELP"
    CALL_CAREGIVER = "CALL_CAREGIVER"


@dataclass
class EmergencyAlert:
    """Record of an explicit patient emergency communication event."""

    alert_id: str
    patient_id: str = "Patient #101"
    emergency_type: EmergencyType = EmergencyType.EMERGENCY
    message: str = "EMERGENCY! IMMEDIATE ASSISTANCE NEEDED!"
    timestamp: float = 0.0
    gaze_confidence: float = 0.0
    blink_confidence: float = 0.0
    acknowledged: bool = False
    acknowledged_at: Optional[float] = None
    acknowledged_by: Optional[str] = None
    disclaimer: str = "Explicit patient communication event only. Not an automated medical diagnostic alert."


@dataclass
class EmergencyAcknowledgeRequest:
    """Payload for caregiver emergency alert acknowledgement."""

    acknowledged_by: str = "Caregiver"
    note: Optional[str] = None
