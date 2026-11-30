"""Virtual Keyboard Layout Generator for Gaze-Based Letter Typing."""

from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Tuple


class KeyType(str, Enum):
    """Classification of virtual keyboard keys."""

    LETTER = "letter"
    SPACE = "space"
    BACKSPACE = "backspace"
    CLEAR = "clear"
    UNDO = "undo"
    CONFIRM = "confirm"


@dataclass
class VirtualKey:
    """Individual virtual keyboard key button with normalized rectangular coordinates."""

    id: str
    label: str
    key_type: KeyType
    value: str
    # Normalized bounding box (min_x, min_y, max_x, max_y)
    rect: Tuple[float, float, float, float]

    def contains_point(self, norm_x: float, norm_y: float) -> bool:
        """Check if normalized point is within key boundary."""
        min_x, min_y, max_x, max_y = self.rect
        return (min_x <= norm_x <= max_x) and (min_y <= norm_y <= max_y)


class VirtualKeyboardLayout:
    """Standard accessible 4-row alphabet and control keyboard layout."""

    @staticmethod
    def get_default_layout() -> List[VirtualKey]:
        """Generate normalized 4-row keyboard layout [0.0, 1.0]."""
        # Keyboard bounding area: X: 0.05 to 0.95, Y: 0.35 to 0.88
        keys: List[VirtualKey] = []

        rows_def = [
            # Row 1 (7 letters)
            [("A", "A", KeyType.LETTER), ("B", "B", KeyType.LETTER), ("C", "C", KeyType.LETTER),
             ("D", "D", KeyType.LETTER), ("E", "E", KeyType.LETTER), ("F", "F", KeyType.LETTER),
             ("G", "G", KeyType.LETTER)],

            # Row 2 (7 letters)
            [("H", "H", KeyType.LETTER), ("I", "I", KeyType.LETTER), ("J", "J", KeyType.LETTER),
             ("K", "K", KeyType.LETTER), ("L", "L", KeyType.LETTER), ("M", "M", KeyType.LETTER),
             ("N", "N", KeyType.LETTER)],

            # Row 3 (7 letters)
            [("O", "O", KeyType.LETTER), ("P", "P", KeyType.LETTER), ("Q", "Q", KeyType.LETTER),
             ("R", "R", KeyType.LETTER), ("S", "S", KeyType.LETTER), ("T", "T", KeyType.LETTER),
             ("U", "U", KeyType.LETTER)],

            # Row 4 (5 letters + Control actions)
            [("V", "V", KeyType.LETTER), ("W", "W", KeyType.LETTER), ("X", "X", KeyType.LETTER),
             ("Y", "Y", KeyType.LETTER), ("Z", "Z", KeyType.LETTER),
             ("SPACE", " ", KeyType.SPACE), ("DEL", "DEL", KeyType.BACKSPACE), ("CONFIRM", "CONFIRM", KeyType.CONFIRM)],
        ]

        x_start, x_end = 0.05, 0.95
        y_start, y_end = 0.36, 0.88
        y_gap = 0.02
        total_rows = len(rows_def)
        row_h = (y_end - y_start - (total_rows - 1) * y_gap) / total_rows

        for r_idx, row in enumerate(rows_def):
            cols_in_row = len(row)
            x_gap = 0.012
            col_w = (x_end - x_start - (cols_in_row - 1) * x_gap) / cols_in_row
            min_y = y_start + r_idx * (row_h + y_gap)
            max_y = min_y + row_h

            for c_idx, (label, val, k_type) in enumerate(row):
                min_x = x_start + c_idx * (col_w + x_gap)
                max_x = min_x + col_w

                key_id = f"key-{label.lower()}"
                keys.append(
                    VirtualKey(
                        id=key_id,
                        label=label,
                        key_type=k_type,
                        value=val,
                        rect=(round(min_x, 4), round(min_y, 4), round(max_x, 4), round(max_y, 4)),
                    )
                )

        return keys
