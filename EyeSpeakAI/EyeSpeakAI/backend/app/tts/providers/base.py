"""Abstract Base Class for Replaceable Text-to-Speech Providers."""

from abc import ABC, abstractmethod
from typing import Optional

from app.tts.schemas import TTSVoiceConfig


class BaseTTSProvider(ABC):
    """Abstract replaceable interface for offline/online TTS engines."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable provider engine name."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if speech synthesis hardware/library is operational."""
        pass

    @abstractmethod
    def speak(self, text: str, config: Optional[TTSVoiceConfig] = None) -> bool:
        """Synthesize and speak phrase.

        Args:
            text: Phrase to speak.
            config: Optional voice configuration (rate, volume, voice ID).

        Returns:
            bool: True if speech synthesis succeeded, False on failure.
        """
        pass

    @abstractmethod
    def stop(self) -> None:
        """Stop active speech synthesis."""
        pass
