"""Data schemas for blink detection events and real-time state."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class BlinkType(str, Enum):
    """Categorization of eye closure events."""

    NONE = "none"
    NOISE = "noise"                           # Under 70ms (frame drop / noise)
    INVOLUNTARY = "involuntary"               # Reflexive natural blink (~80-200ms)
    INTENTIONAL = "intentional"               # Voluntary intentional blink (~220-850ms)
    PROLONGED_CLOSURE = "prolonged_closure"   # Resting eyes / looking down (> 850ms)


@dataclass
class BlinkEvent:
    """Record of a completed eye closure event."""

    blink_type: BlinkType
    is_intentional: bool
    duration_ms: float
    confidence: float
    timestamp: float
    peak_closed_ear: float
    left_ear: float
    right_ear: float


@dataclass
class BlinkState:
    """Real-time diagnostic state of the blink detector for a single frame."""

    # Raw and Smoothed Eye Openness Metrics (EAR)
    left_ear_raw: float = 0.0
    right_ear_raw: float = 0.0
    left_ear_smoothed: float = 0.0
    right_ear_smoothed: float = 0.0
    combined_ear: float = 0.0

    # Closure State
    is_closed: bool = False
    current_closure_duration_ms: float = 0.0

    # Trigger & Telemetry
    is_intentional_blink_active: bool = False  # True during the visual confirmation pulse
    confidence: float = 0.0
    in_debounce: bool = False
    debounce_remaining_ms: float = 0.0

    # Aggregate Counters
    total_intentional_blinks: int = 0
    total_involuntary_blinks: int = 0
    total_prolonged_closures: int = 0

    # Most recent completed event
    last_blink_event: Optional[BlinkEvent] = None
