"""Offline Local Pyttsx3 TTS Provider for Windows SAPI5 / Cross-Platform Native Speech."""

import logging
import threading
from typing import Optional

from app.tts.providers.base import BaseTTSProvider
from app.tts.schemas import TTSVoiceConfig

logger = logging.getLogger("eyespeak.tts.pyttsx3")

try:
    import pyttsx3
    HAS_PYTTSX3 = True
except ImportError:
    HAS_PYTTSX3 = False


class Pyttsx3TTSProvider(BaseTTSProvider):
    """Local offline TTS provider leveraging native OS speech engines (SAPI5 on Windows)."""

    def __init__(self, default_config: Optional[TTSVoiceConfig] = None):
        self.default_config = default_config or TTSVoiceConfig()
        self._lock = threading.Lock()
        self._engine: Optional[Any] = None
        self._is_available = HAS_PYTTSX3

        if HAS_PYTTSX3:
            self._init_engine()

    def _init_engine(self) -> None:
        """Initialize pyttsx3 engine instance."""
        try:
            self._engine = pyttsx3.init()
            self._apply_config(self.default_config)
            logger.info("Pyttsx3 local offline TTS engine initialized successfully.")
        except Exception as e:
            logger.error("Failed to initialize pyttsx3 TTS engine: %s", e)
            self._is_available = False
            self._engine = None

    def _apply_config(self, config: TTSVoiceConfig) -> None:
        """Apply voice rate, volume, and voice ID settings."""
        if not self._engine:
            return

        try:
            self._engine.setProperty("rate", config.rate_wpm)
            self._engine.setProperty("volume", config.volume)
            if config.voice_id:
                self._engine.setProperty("voice", config.voice_id)
        except Exception as e:
            logger.warning("Error setting pyttsx3 voice properties: %s", e)

    @property
    def name(self) -> str:
        return "Pyttsx3 Native Offline Engine"

    def is_available(self) -> bool:
        return self._is_available and (self._engine is not None)

    def speak(self, text: str, config: Optional[TTSVoiceConfig] = None) -> bool:
        """Synthesize and speak text on a dedicated background thread."""
        if not self.is_available() or not text.strip():
            logger.warning("TTS speech requested but pyttsx3 provider is unavailable.")
            return False

        active_cfg = config or self.default_config

        def _worker():
            with self._lock:
                try:
                    # Re-initialize engine instance for thread safety if required
                    local_engine = pyttsx3.init()
                    local_engine.setProperty("rate", active_cfg.rate_wpm)
                    local_engine.setProperty("volume", active_cfg.volume)
                    if active_cfg.voice_id:
                        local_engine.setProperty("voice", active_cfg.voice_id)

                    logger.debug("Pyttsx3 speaking: '%s'", text)
                    local_engine.say(text)
                    local_engine.runAndWait()
                    local_engine.stop()
                except Exception as e:
                    logger.error("Pyttsx3 speech synthesis error: %s", e)

        # Run synthesis in background thread so camera loop is unblocked
        t = threading.Thread(target=_worker, daemon=True)
        t.start()
        return True

    def stop(self) -> None:
        """Stop current speech output."""
        if self._engine:
            try:
                self._engine.stop()
            except Exception as e:
                logger.warning("Error stopping pyttsx3 engine: %s", e)
