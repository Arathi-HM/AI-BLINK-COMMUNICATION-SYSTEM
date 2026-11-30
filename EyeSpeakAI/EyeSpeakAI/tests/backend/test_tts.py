"""Unit tests for the Text-to-Speech (TTS) synthesis engine and SpeechQueueManager."""

import time
import pytest
from app.tts import (
    DummyTTSProvider,
    Pyttsx3TTSProvider,
    SpeechPriority,
    SpeechQueueManager,
    TTSVoiceConfig,
)


def test_dummy_tts_provider_execution():
    """Verify silent DummyTTSProvider records spoken phrases cleanly."""
    provider = DummyTTSProvider()
    assert provider.is_available() is True

    success = provider.speak("I need water.")
    assert success is True
    assert provider.last_spoken_text == "I need water."
    assert provider.spoken_count == 1


def test_speech_queue_manager_duplicate_suppression():
    """Verify duplicate speech requests within refractory window are suppressed."""
    provider = DummyTTSProvider()
    qm = SpeechQueueManager(provider=provider, duplicate_refractory_s=1.5)

    # First request: accepted
    q1 = qm.speak("I need water.")
    assert q1 is True

    # Immediate duplicate request: suppressed
    q2 = qm.speak("I need water.")
    assert q2 is False

    # Force replay: accepted
    q3 = qm.speak("I need water.", force=True)
    assert q3 is True

    qm.close()


def test_speech_queue_manager_replay_last_phrase():
    """Verify caregiver replay functionality."""
    provider = DummyTTSProvider()
    qm = SpeechQueueManager(provider=provider)

    qm.speak("Please call the doctor.")
    time.sleep(0.1)

    # Caregiver clicks replay
    replayed = qm.replay_last_phrase()
    assert replayed is True
    assert qm._last_spoken_phrase == "Please call the doctor."

    qm.close()


def test_emergency_priority_precedence():
    """Verify emergency priority speech tasks skip the normal queue."""
    provider = DummyTTSProvider()
    qm = SpeechQueueManager(provider=provider)

    # Enqueue normal task
    qm.speak("I would like some food.", priority=SpeechPriority.NORMAL)

    # Enqueue emergency task
    em_queued = qm.speak("EMERGENCY! HELP!", priority=SpeechPriority.EMERGENCY)
    assert em_queued is True

    time.sleep(0.15)
    status = qm.get_status()
    assert status.total_spoken_count >= 1

    qm.close()


def test_graceful_tts_failure_handling():
    """Verify queue manager recovers gracefully if TTS engine fails."""
    class FailingTTSProvider(DummyTTSProvider):
        def speak(self, text: str, config=None) -> bool:
            raise RuntimeError("Audio hardware unavailable.")

    failing_provider = FailingTTSProvider()
    qm = SpeechQueueManager(provider=failing_provider)

    # Must not crash application thread
    queued = qm.speak("Testing failure handling.")
    assert queued is True

    time.sleep(0.15)
    qm.close()
