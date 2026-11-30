"""Data schemas for Communication-System Analytics & Performance Metrics.

Disclaimer:
Communication-System Performance Metrics Only. Not a Medical Diagnostic Tool.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class ItemFrequency:
    """Frequency count for selected icons or typed words."""

    item: str
    count: int
    category: Optional[str] = None


@dataclass
class CommunicationMetricsSummary:
    """Aggregated performance metrics for patient communication sessions."""

    patient_id: int
    patient_code: str = "P-101"
    total_selections: int = 0
    successful_selections: int = 0
    cancelled_selections: int = 0
    blink_count: int = 0
    average_dwell_time_ms: float = 1200.0
    average_message_creation_time_s: float = 0.0
    average_gaze_confidence: float = 0.0
    average_blink_confidence: float = 0.0
    emergency_selections_count: int = 0
    top_selected_icons: List[Dict[str, Any]] = field(default_factory=list)
    top_used_words: List[Dict[str, Any]] = field(default_factory=list)
    daily_trends: List[Dict[str, Any]] = field(default_factory=list)
    disclaimer: str = (
        "Communication-System Performance Metrics Only. "
        "This data measures human-computer interface efficiency and is NOT a medical diagnostic metric."
    )
