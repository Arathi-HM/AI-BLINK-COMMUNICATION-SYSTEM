"""Data schemas for Text-to-Speech configuration and speech task queue."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class SpeechPriority(int, Enum):
    """Priority levels for speech synthesis tasks."""

    NORMAL = 0
    HIGH = 5
    EMERGENCY = 10


@dataclass
class TTSVoiceConfig:
    """Configuration parameters for TTS voice synthesis."""

    rate_wpm: int = 165                 # Words per minute (speech rate)
    volume: float = 0.95                # Volume level (0.0 to 1.0)
    voice_id: Optional[str] = None       # Engine-specific voice identifier


@dataclass
class SpeechTask:
    """Atomic speech synthesis task record."""

    task_id: str
    text: str
    priority: SpeechPriority = SpeechPriority.NORMAL
    timestamp: float = 0.0
    config: Optional[TTSVoiceConfig] = None


@dataclass
class TTSStatus:
    """Real-time diagnostic status of the speech queue manager."""

    is_speaking: bool = False
    active_task_text: Optional[str] = None
    queue_length: int = 0
    engine_name: str = "pyttsx3"
    total_spoken_count: int = 0
