"""Schemas for the Message Composition Engine, Virtual Keyboard, and Token Streams."""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional


class InputType(str, Enum):
    """Type of input token added to the message stream."""

    ICON = "icon"                # Pre-defined clinical icon (e.g. Water -> "I need water.")
    WORD = "word"                # Word token (e.g. "Water", "Please", "Doctor")
    CHARACTER = "character"      # Single alphabet character (e.g. 'A', 'B')
    CONTROL = "control"          # Control action (Space, Backspace, Clear, Undo, Confirm)


class ControlAction(str, Enum):
    """Control commands for message editing."""

    SPACE = "space"
    DELETE_CHAR = "delete_char"
    DELETE_WORD = "delete_word"
    CLEAR = "clear"
    UNDO = "undo"
    CONFIRM = "confirm"
    CANCEL = "cancel"


@dataclass
class MessageToken:
    """Individual atomic input token in the message builder history."""

    token_type: InputType
    raw_value: str
    expanded_text: str
    timestamp: float


@dataclass
class ComposedMessage:
    """Complete message state object emitted by MessageBuilder."""

    text: str                                    # Normalized display text
    spoken_text: str                             # Polished text formatted for Text-to-Speech
    tokens: List[MessageToken] = field(default_factory=list)
    is_confirmed: bool = False
    is_cancelled: bool = False
    is_emergency: bool = False
    created_at: float = 0.0
    confirmed_at: Optional[float] = None
