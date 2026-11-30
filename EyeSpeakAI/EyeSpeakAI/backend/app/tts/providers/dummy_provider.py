"""Headless Silent Dummy TTS Provider for testing without sound hardware."""

import logging
from typing import Optional

from app.tts.providers.base import BaseTTSProvider
from app.tts.schemas import TTSVoiceConfig

logger = logging.getLogger("eyespeak.tts.dummy")


class DummyTTSProvider(BaseTTSProvider):
    """Silent mock TTS provider for automated testing and headless servers."""

    def __init__(self):
        self.last_spoken_text: Optional[str] = None
        self.spoken_count: int = 0

    @property
    def name(self) -> str:
        return "Silent Headless Test Engine"

    def is_available(self) -> bool:
        return True

    def speak(self, text: str, config: Optional[TTSVoiceConfig] = None) -> bool:
        """Record spoken text without emitting real audio."""
        if not text.strip():
            return False
        self.last_spoken_text = text
        self.spoken_count += 1
        logger.info("DummyTTS spoke silently: '%s'", text)
        return True

    def stop(self) -> None:
        """No-op for silent provider."""
        pass
