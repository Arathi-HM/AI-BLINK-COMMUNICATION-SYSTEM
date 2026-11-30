"""Schemas for the Patient Communication Board and Intentional Selection State Machine."""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Tuple


class BoardState(str, Enum):
    """Explicit lifecycle states of the patient communication selection state machine."""

    IDLE = "idle"                              # No item focused or tracking confidence below threshold
    GAZING = "gazing"                          # Gaze entered an item's bounding box
    DWELLING = "dwelling"                      # Stable gaze maintained; dwell timer accumulating
    READY = "ready"                            # Dwell threshold reached; item primed, waiting for blink confirmation
    BLINK_CONFIRMATION = "blink_confirmation"  # Valid intentional blink registered during READY window
    SELECTED = "selected"                      # Selection committed; visual confirmation pulse active
    ERROR = "error"                            # Face/gaze tracking lost or critical occlusion


class BoardCategory(str, Enum):
    """Communication categories."""

    NEEDS = "NEEDS"
    HEALTH = "HEALTH"
    COMMUNICATION = "COMMUNICATION"
    EMERGENCY = "EMERGENCY"


@dataclass
class BoardItem:
    """Selectable card item with normalized screen bounding box coordinates [0.0, 1.0]."""

    id: str
    label: str
    spoken_text: str
    category: BoardCategory
    # Normalized bounding box: (min_x, min_y, max_x, max_y)
    rect: Tuple[float, float, float, float]
    icon_symbol: str = "•"
    is_emergency: bool = False

    def contains_point(self, norm_x: float, norm_y: float) -> bool:
        """Check if normalized gaze point lies within this item's bounding box."""
        min_x, min_y, max_x, max_y = self.rect
        return (min_x <= norm_x <= max_x) and (min_y <= norm_y <= max_y)


@dataclass
class SelectionEvent:
    """Committed item selection event packet."""

    item_id: str
    item_label: str
    spoken_text: str
    category: BoardCategory
    timestamp: float
    gaze_confidence: float
    blink_confidence: float
    is_emergency: bool = False


@dataclass
class BoardTelemetry:
    """Full integrated telemetry packet emitted every frame."""

    state: BoardState = BoardState.IDLE
    active_item: Optional[BoardItem] = None
    dwell_progress: float = 0.0               # 0.0 to 1.0
    dwell_elapsed_s: float = 0.0

    # Gaze Metrics
    gaze_norm_x: float = 0.5
    gaze_norm_y: float = 0.5
    gaze_screen_x: int = 640
    gaze_screen_y: int = 360
    gaze_confidence: float = 0.0
    is_gaze_fixated: bool = False

    # Blink Metrics
    is_blink_detected: bool = False
    blink_confidence: float = 0.0
    ear: float = 0.0

    # Message State
    current_composed_message: str = ""
    last_selected_event: Optional[SelectionEvent] = None
    timestamp: float = 0.0
