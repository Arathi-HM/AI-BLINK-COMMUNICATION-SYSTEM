"""Configuration and standard item layout geometry for Patient Communication Board."""

from dataclasses import dataclass, field
from typing import Dict, List
from app.board.schemas import BoardCategory, BoardItem


@dataclass
class BoardConfig:
    """Configurable thresholds for gaze dwell and blink-confirmed selection."""

    # Gaze Dwell Timing
    dwell_time_s: float = 1.20              # Dwell duration required to reach READY state
    min_gaze_confidence: float = 0.55       # Minimum gaze confidence required for dwell
    min_fixation_stability: float = 0.40    # Minimum fixation stability to maintain dwell

    # Blink Confirmation
    min_blink_confidence: float = 0.50      # Minimum blink detector confidence to confirm
    ready_timeout_s: float = 2.80           # Maximum time an item stays READY waiting for a blink

    # Selection & Refractory Cooldown
    selection_hold_s: float = 0.50          # Duration to hold SELECTED state visual pulse
    post_selection_debounce_s: float = 0.70 # Cooldown period preventing double selection

    # Screen dimensions
    screen_width: int = 1280
    screen_height: int = 720


def get_default_board_items(active_category: BoardCategory = BoardCategory.NEEDS) -> List[BoardItem]:
    """Generate layout of selectable card items with normalized rectangular bounds [0.0, 1.0]."""
    # 2 rows x 3 columns grid in center of screen
    # Normalized bounds: X: 0.08 to 0.92, Y: 0.32 to 0.88
    cols = 3
    rows = 2

    x_start, x_end = 0.06, 0.94
    y_start, y_end = 0.32, 0.88
    x_gap = 0.02
    y_gap = 0.03

    card_w = (x_end - x_start - (cols - 1) * x_gap) / cols
    card_h = (y_end - y_start - (rows - 1) * y_gap) / rows

    # Raw item catalogue
    items_by_cat: Dict[BoardCategory, List[dict]] = {
        BoardCategory.NEEDS: [
            {"id": "need-water", "label": "Water", "text": "I would like some water to drink, please.", "icon": "💧"},
            {"id": "need-food", "label": "Food", "text": "I am hungry. I would like some food.", "icon": "🍽️"},
            {"id": "need-medicine", "label": "Medicine", "text": "It is time for my medicine, please.", "icon": "💊"},
            {"id": "need-washroom", "label": "Washroom", "text": "I need assistance going to the washroom.", "icon": "🚻"},
            {"id": "need-sleep", "label": "Sleep", "text": "I am tired and would like to sleep.", "icon": "🛌"},
            {"id": "need-pillow", "label": "Pillow", "text": "Please adjust my pillow and head posture.", "icon": "🛏️"},
        ],
        BoardCategory.HEALTH: [
            {"id": "health-pain", "label": "Pain", "text": "I am experiencing pain.", "icon": "⚡"},
            {"id": "health-uncomfortable", "label": "Uncomfortable", "text": "I feel uncomfortable in this position.", "icon": "😣"},
            {"id": "health-breathing", "label": "Breathing difficulty", "text": "I am having difficulty breathing.", "icon": "🫁"},
            {"id": "health-cold", "label": "Feeling cold", "text": "I am feeling cold. Please provide a blanket.", "icon": "🥶"},
            {"id": "health-hot", "label": "Feeling hot", "text": "I am feeling too warm.", "icon": "🥵"},
            {"id": "health-nurse", "label": "Nurse", "text": "Please call the on-duty nurse.", "icon": "🩺"},
        ],
        BoardCategory.COMMUNICATION: [
            {"id": "comm-yes", "label": "Yes", "text": "Yes.", "icon": "👍"},
            {"id": "comm-no", "label": "No", "text": "No.", "icon": "👎"},
            {"id": "comm-help", "label": "Help", "text": "Please come here and help me.", "icon": "🆘"},
            {"id": "comm-caregiver", "label": "Call caregiver", "text": "Please notify the caregiver to come to my room.", "icon": "🔔"},
            {"id": "comm-family", "label": "Call family", "text": "I would like to speak with my family, please.", "icon": "👨‍👩‍👧"},
            {"id": "comm-doctor", "label": "Doctor", "text": "Please request the doctor to examine me.", "icon": "👨‍⚕️"},
        ],
        BoardCategory.EMERGENCY: [
            {"id": "emergency-urgent", "label": "EMERGENCY", "text": "EMERGENCY! IMMEDIATE ASSISTANCE NEEDED!", "icon": "🚨", "is_emergency": True},
            {"id": "comm-help-em", "label": "Urgent Help", "text": "Help me immediately!", "icon": "🆘", "is_emergency": True},
            {"id": "health-pain-em", "label": "Severe Pain", "text": "I am in severe acute pain!", "icon": "⚡", "is_emergency": True},
            {"id": "health-breath-em", "label": "Cannot Breathe", "text": "I cannot breathe!", "icon": "🫁", "is_emergency": True},
            {"id": "comm-caregiver-em", "label": "Alarm Nurse", "text": "Sound alarm for nurse!", "icon": "🔔", "is_emergency": True},
            {"id": "comm-doctor-em", "label": "Code Alert", "text": "Doctor emergency code alert!", "icon": "🚨", "is_emergency": True},
        ],
    }

    raw_list = items_by_cat.get(active_category, items_by_cat[BoardCategory.NEEDS])
    board_items: List[BoardItem] = []

    for i, it in enumerate(raw_list[:6]):
        r = i // cols
        c = i % cols
        min_x = x_start + c * (card_w + x_gap)
        max_x = min_x + card_w
        min_y = y_start + r * (card_h + y_gap)
        max_y = min_y + card_h

        board_items.append(
            BoardItem(
                id=it["id"],
                label=it["label"],
                spoken_text=it["text"],
                category=active_category,
                rect=(round(min_x, 4), round(min_y, 4), round(max_x, 4), round(max_y, 4)),
                icon_symbol=it.get("icon", "•"),
                is_emergency=it.get("is_emergency", False),
            )
        )

    return board_items
