"""Text-to-Speech (TTS) Synthesis Subsystem."""

from app.tts.providers.base import BaseTTSProvider
from app.tts.providers.dummy_provider import DummyTTSProvider
from app.tts.providers.pyttsx3_provider import Pyttsx3TTSProvider
from app.tts.queue_manager import SpeechQueueManager
from app.tts.schemas import SpeechPriority, SpeechTask, TTSStatus, TTSVoiceConfig

# Global default TTS queue manager instance
tts_manager = SpeechQueueManager()

__all__ = [
    "SpeechPriority",
    "SpeechTask",
    "TTSVoiceConfig",
    "TTSStatus",
    "BaseTTSProvider",
    "Pyttsx3TTSProvider",
    "DummyTTSProvider",
    "SpeechQueueManager",
    "tts_manager",
]
