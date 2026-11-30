"""Speech Queue Manager: Thread-safe queueing, duplicate suppression, and priority speech dispatch."""

import logging
import queue
import threading
import time
from typing import Dict, Optional

from app.tts.providers.base import BaseTTSProvider
from app.tts.providers.dummy_provider import DummyTTSProvider
from app.tts.providers.pyttsx3_provider import Pyttsx3TTSProvider
from app.tts.schemas import SpeechPriority, SpeechTask, TTSStatus, TTSVoiceConfig

logger = logging.getLogger("eyespeak.tts.queue")


class SpeechQueueManager:
    """Manages sequential speech synthesis, duplicate suppression, priority emergency interrupts, and replay."""

    def __init__(
        self,
        provider: Optional[BaseTTSProvider] = None,
        duplicate_refractory_s: float = 2.0,
    ):
        # Select operational provider (Pyttsx3 if available, else Dummy)
        if provider is not None:
            self.provider = provider
        else:
            pyttsx3_p = Pyttsx3TTSProvider()
            self.provider = pyttsx3_p if pyttsx3_p.is_available() else DummyTTSProvider()

        self.duplicate_refractory_s = duplicate_refractory_s

        # Priority Queue: stores (-priority, timestamp, SpeechTask)
        self._task_queue: queue.PriorityQueue = queue.PriorityQueue()
        self._lock = threading.Lock()

        # Cache of recently spoken phrases -> timestamp
        self._recent_phrases: Dict[str, float] = {}

        # Status & Worker State
        self._is_speaking: bool = False
        self._active_task: Optional[SpeechTask] = None
        self._last_spoken_phrase: Optional[str] = None
        self._total_spoken_count: int = 0
        self._stop_event = threading.Event()

        # Start background consumer worker
        self._worker_thread = threading.Thread(target=self._queue_worker, daemon=True)
        self._worker_thread.start()
        logger.info("SpeechQueueManager initialized using provider [%s].", self.provider.name)

    def speak(
        self,
        text: str,
        priority: SpeechPriority = SpeechPriority.NORMAL,
        config: Optional[TTSVoiceConfig] = None,
        force: bool = False,
    ) -> bool:
        """Enqueue phrase for speech synthesis.

        Args:
            text: Phrase to speak.
            priority: SpeechPriority level (NORMAL, HIGH, EMERGENCY).
            config: Optional voice settings.
            force: If True, bypasses duplicate suppression (useful for caregiver replay).

        Returns:
            bool: True if task was queued/accepted, False if suppressed as duplicate.
        """
        clean_text = text.strip()
        if not clean_text:
            return False

        now = time.perf_counter()
        normalized = clean_text.lower()

        # 1. Prevent Duplicate Speech (unless force=True)
        if not force and priority != SpeechPriority.EMERGENCY:
            last_time = self._recent_phrases.get(normalized, 0.0)
            if (now - last_time) < self.duplicate_refractory_s:
                logger.debug("Suppressed duplicate speech request: '%s' (within %.1fs window)", clean_text, self.duplicate_refractory_s)
                return False

        self._recent_phrases[normalized] = now

        # 2. Construct SpeechTask
        task_id = f"task-{int(now * 1000)}"
        task = SpeechTask(
            task_id=task_id,
            text=clean_text,
            priority=priority,
            timestamp=now,
            config=config,
        )

        # 3. Handle Emergency Interrupt
        if priority == SpeechPriority.EMERGENCY and self._is_speaking:
            logger.info("Emergency priority speech task interrupting active speech!")
            self.provider.stop()

        # Enqueue with negative priority so higher priority numbers come first
        self._task_queue.put((-int(priority), now, task))
        logger.info("Queued speech task [%s] (Priority: %s): '%s'", task_id, priority.name, clean_text)
        return True

    def replay_last_phrase(self) -> bool:
        """Replay the most recently spoken phrase (e.g. when caregiver clicks Replay)."""
        if not self._last_spoken_phrase:
            logger.warning("Replay requested but no previous phrase exists.")
            return False

        logger.info("Replaying last spoken phrase: '%s'", self._last_spoken_phrase)
        return self.speak(self._last_spoken_phrase, priority=SpeechPriority.HIGH, force=True)

    def clear_queue(self) -> None:
        """Clear all pending queued speech tasks."""
        with self._lock:
            while not self._task_queue.empty():
                try:
                    self._task_queue.get_nowait()
                except queue.Empty:
                    break
        logger.info("Speech queue cleared.")

    def get_status(self) -> TTSStatus:
        """Return real-time diagnostic status of the speech queue manager."""
        return TTSStatus(
            is_speaking=self._is_speaking,
            active_task_text=self._active_task.text if self._active_task else None,
            queue_length=self._task_queue.qsize(),
            engine_name=self.provider.name,
            total_spoken_count=self._total_spoken_count,
        )

    def _queue_worker(self) -> None:
        """Background consumer worker processing queued speech tasks sequentially."""
        while not self._stop_event.is_set():
            try:
                # Wait for task with timeout
                item = self._task_queue.get(timeout=0.2)
                _, _, task = item

                self._is_speaking = True
                self._active_task = task
                self._last_spoken_phrase = task.text

                # Execute speech synthesis via provider
                success = self.provider.speak(task.text, config=task.config)
                if success:
                    self._total_spoken_count += 1

                self._task_queue.task_done()

            except queue.Empty:
                self._is_speaking = False
                self._active_task = None
            except Exception as e:
                logger.error("Error in speech queue worker thread: %s", e)
                self._is_speaking = False
                self._active_task = None

    def close(self) -> None:
        """Shut down worker thread and stop active synthesis."""
        self._stop_event.set()
        self.provider.stop()
