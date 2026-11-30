"""Intentional Blink Detection Engine with temporal smoothing, hysteresis, and debounce."""

import logging
import time
from typing import Optional

from app.blink.config import BlinkConfig
from app.blink.ear import compute_eye_openness_metrics
from app.blink.schemas import BlinkEvent, BlinkState, BlinkType
from app.vision.schemas import FaceLandmarksResult

logger = logging.getLogger("eyespeak.blink.detector")


class IntentionalBlinkDetector:
    """Stateful detector that distinguishes intentional blinks from involuntary blinks and noise."""

    def __init__(self, config: Optional[BlinkConfig] = None):
        self.config = config or BlinkConfig()

        # State tracking
        self._is_currently_closed: bool = False
        self._closure_start_time: Optional[float] = None
        self._peak_closed_ear: float = 1.0

        # Debounce and visual feedback pulse timers
        self._debounce_until: float = 0.0
        self._pulse_until: float = 0.0

        # Smoothed EAR values (Exponential Moving Average)
        self._left_ear_smooth: Optional[float] = None
        self._right_ear_smooth: Optional[float] = None
        self._combined_ear_smooth: Optional[float] = None

        # Statistics
        self._total_intentional: int = 0
        self._total_involuntary: int = 0
        self._total_prolonged: int = 0
        self._last_event: Optional[BlinkEvent] = None

    def reset(self) -> None:
        """Reset internal state machine and counters."""
        self._is_currently_closed = False
        self._closure_start_time = None
        self._peak_closed_ear = 1.0
        self._debounce_until = 0.0
        self._pulse_until = 0.0
        self._left_ear_smooth = None
        self._right_ear_smooth = None
        self._combined_ear_smooth = None
        self._total_intentional = 0
        self._total_involuntary = 0
        self._total_prolonged = 0
        self._last_event = None

    def update(
        self,
        vision_result: FaceLandmarksResult,
        image_width: int = 1280,
        image_height: int = 720,
        current_time: Optional[float] = None,
    ) -> BlinkState:
        """Process the latest vision landmarks and update blink state machine.

        Args:
            vision_result: FaceLandmarksResult containing left and right eye landmarks.
            image_width: Image frame pixel width.
            image_height: Image frame pixel height.
            current_time: Optional explicit timestamp (seconds); uses time.perf_counter() if None.

        Returns:
            BlinkState: Current real-time blink state and metrics.
        """
        now = current_time if current_time is not None else time.perf_counter()

        # Handle absent face: safely cancel in-progress closure without triggering phantom blinks
        if not vision_result.face_detected or not vision_result.left_eye or not vision_result.right_eye:
            if self._is_currently_closed:
                logger.debug("Face lost during eye closure; resetting closure tracking.")
                self._is_currently_closed = False
                self._closure_start_time = None

            return self._build_state(
                left_raw=0.0,
                right_raw=0.0,
                is_closed=False,
                closure_duration=0.0,
                now=now,
            )

        # 1. Compute Raw Eye Openness (EAR)
        left_raw, right_raw, combined_raw = compute_eye_openness_metrics(
            vision_result.left_eye,
            vision_result.right_eye,
            image_width,
            image_height,
        )

        # 2. Apply Temporal Exponential Moving Average (EMA) Smoothing
        alpha = self.config.smoothing_alpha
        if self._left_ear_smooth is None:
            self._left_ear_smooth = left_raw
            self._right_ear_smooth = right_raw
            self._combined_ear_smooth = combined_raw
        else:
            self._left_ear_smooth = alpha * left_raw + (1.0 - alpha) * self._left_ear_smooth
            self._right_ear_smooth = alpha * right_raw + (1.0 - alpha) * self._right_ear_smooth
            self._combined_ear_smooth = alpha * combined_raw + (1.0 - alpha) * self._combined_ear_smooth

        combined_smooth = self._combined_ear_smooth

        # 3. Multi-Frame State Machine with Hysteresis
        in_debounce = now < self._debounce_until
        debounce_remaining = max(0.0, (self._debounce_until - now) * 1000.0)
        current_closure_duration_ms = 0.0

        if not self._is_currently_closed:
            # Check for Eye Closure Transition (EAR drops below closed threshold)
            if combined_smooth <= self.config.ear_closed_threshold:
                self._is_currently_closed = True
                self._closure_start_time = now
                self._closure_started_in_debounce = in_debounce
                self._peak_closed_ear = combined_smooth
                current_closure_duration_ms = 0.0
        else:
            # Eyes are currently closed
            closure_duration_s = now - (self._closure_start_time or now)
            current_closure_duration_ms = closure_duration_s * 1000.0
            if combined_smooth < self._peak_closed_ear:
                self._peak_closed_ear = combined_smooth

            # Check for Eye Re-Opening Transition (EAR rises above open threshold)
            if combined_smooth >= self.config.ear_open_threshold:
                self._is_currently_closed = False
                total_duration_ms = current_closure_duration_ms
                started_in_db = getattr(self, "_closure_started_in_debounce", False)
                self._closure_start_time = None

                # Categorize the completed blink event
                self._evaluate_blink_event(
                    duration_ms=total_duration_ms,
                    peak_ear=self._peak_closed_ear,
                    left_ear=self._left_ear_smooth,
                    right_ear=self._right_ear_smooth,
                    in_debounce=(in_debounce or started_in_db),
                    timestamp=now,
                )

        return self._build_state(
            left_raw=left_raw,
            right_raw=right_raw,
            is_closed=self._is_currently_closed,
            closure_duration=current_closure_duration_ms,
            now=now,
        )

    def _evaluate_blink_event(
        self,
        duration_ms: float,
        peak_ear: float,
        left_ear: float,
        right_ear: float,
        in_debounce: bool,
        timestamp: float,
    ) -> None:
        """Classify a completed eye closure event and trigger action if intentional."""
        # 1. Reject sensor noise / sub-frame glitch
        if duration_ms < self.config.min_involuntary_duration_ms:
            logger.debug("Rejected blink noise (duration: %.1fms)", duration_ms)
            return

        # 2. Involuntary Reflexive Blink (~80ms - 220ms)
        if duration_ms < self.config.min_intentional_duration_ms:
            self._total_involuntary += 1
            self._last_event = BlinkEvent(
                blink_type=BlinkType.INVOLUNTARY,
                is_intentional=False,
                duration_ms=duration_ms,
                confidence=0.0,
                timestamp=timestamp,
                peak_closed_ear=peak_ear,
                left_ear=left_ear,
                right_ear=right_ear,
            )
            logger.debug("Recorded involuntary natural blink (%.1fms)", duration_ms)
            return

        # 3. Intentional Voluntary Blink (~220ms - 850ms)
        if duration_ms <= self.config.max_intentional_duration_ms:
            if in_debounce:
                logger.debug("Intentional blink ignored due to active debounce cooldown.")
                return

            confidence = self._compute_confidence(duration_ms, left_ear, right_ear, peak_ear)
            self._total_intentional += 1
            self._debounce_until = timestamp + (self.config.debounce_time_ms / 1000.0)
            self._pulse_until = timestamp + (self.config.confirmation_pulse_duration_ms / 1000.0)

            self._last_event = BlinkEvent(
                blink_type=BlinkType.INTENTIONAL,
                is_intentional=True,
                duration_ms=duration_ms,
                confidence=confidence,
                timestamp=timestamp,
                peak_closed_ear=peak_ear,
                left_ear=left_ear,
                right_ear=right_ear,
            )
            logger.info(">>> INTENTIONAL BLINK DETECTED! Duration: %.1fms | Confidence: %.2f", duration_ms, confidence)
            return

        # 4. Prolonged Closure / Rest / Gaze Away (> 850ms)
        self._total_prolonged += 1
        self._last_event = BlinkEvent(
            blink_type=BlinkType.PROLONGED_CLOSURE,
            is_intentional=False,
            duration_ms=duration_ms,
            confidence=0.0,
            timestamp=timestamp,
            peak_closed_ear=peak_ear,
            left_ear=left_ear,
            right_ear=right_ear,
        )
        logger.debug("Recorded prolonged eye closure (%.1fms)", duration_ms)

    def _compute_confidence(
        self, duration_ms: float, left_ear: float, right_ear: float, peak_ear: float
    ) -> float:
        """Compute normalized confidence score [0.0, 1.0] for an intentional blink."""
        # A. Duration Score (Gaussian-like curve centered at ideal_intentional_duration_ms)
        ideal = self.config.ideal_intentional_duration_ms
        min_d = self.config.min_intentional_duration_ms
        max_d = self.config.max_intentional_duration_ms
        duration_spread = (max_d - min_d) / 2.0
        dur_score = max(0.0, 1.0 - (abs(duration_ms - ideal) / duration_spread) ** 2)

        # B. Symmetry Score (both eyes closed equally)
        ear_diff = abs(left_ear - right_ear)
        combined = (left_ear + right_ear) / 2.0 + 1e-4
        sym_score = max(0.0, 1.0 - (ear_diff / (combined * 2.0)))

        # C. Depth Score (how completely the eyes closed)
        depth_score = max(0.0, min(1.0, (self.config.ear_open_threshold - peak_ear) / self.config.ear_open_threshold))

        # Weighted aggregate
        confidence = (0.50 * dur_score) + (0.25 * sym_score) + (0.25 * depth_score)
        return round(float(min(1.0, max(0.2, confidence))), 3)

    def _build_state(
        self,
        left_raw: float,
        right_raw: float,
        is_closed: bool,
        closure_duration: float,
        now: float,
    ) -> BlinkState:
        """Construct the immutable BlinkState for the current frame."""
        is_pulse_active = now < self._pulse_until
        in_debounce = now < self._debounce_until
        debounce_remaining = max(0.0, (self._debounce_until - now) * 1000.0)

        # Current confidence
        current_conf = self._last_event.confidence if (self._last_event and is_pulse_active) else 0.0

        return BlinkState(
            left_ear_raw=left_raw,
            right_ear_raw=right_raw,
            left_ear_smoothed=round(self._left_ear_smooth or 0.0, 4),
            right_ear_smoothed=round(self._right_ear_smooth or 0.0, 4),
            combined_ear=round(self._combined_ear_smooth or 0.0, 4),
            is_closed=is_closed,
            current_closure_duration_ms=round(closure_duration, 1),
            is_intentional_blink_active=is_pulse_active,
            confidence=current_conf,
            in_debounce=in_debounce,
            debounce_remaining_ms=round(debounce_remaining, 1),
            total_intentional_blinks=self._total_intentional,
            total_involuntary_blinks=self._total_involuntary,
            total_prolonged_closures=self._total_prolonged,
            last_blink_event=self._last_event,
        )
