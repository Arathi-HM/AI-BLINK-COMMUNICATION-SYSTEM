"""Patient Communication Board and Selection State Machine Subsystem."""

from app.board.config import BoardConfig, get_default_board_items
from app.board.manager import IntegratedCommunicationManager
from app.board.schemas import (
    BoardCategory,
    BoardItem,
    BoardState,
    BoardTelemetry,
    SelectionEvent,
)
from app.board.state_machine import SelectionStateMachine
from app.board.visualizer import BoardVisualizer

__all__ = [
    "BoardConfig",
    "get_default_board_items",
    "BoardCategory",
    "BoardItem",
    "BoardState",
    "BoardTelemetry",
    "SelectionEvent",
    "SelectionStateMachine",
    "BoardVisualizer",
    "IntegratedCommunicationManager",
]
