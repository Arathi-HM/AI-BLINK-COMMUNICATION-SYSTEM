"""Selection State Machine: Explicit 7-state lifecycle coordinating gaze dwell and blink confirmation."""

import logging
import time
from typing import List, Optional, Tuple

from app.blink.schemas import BlinkEvent
from app.board.config import BoardConfig, get_default_board_items
from app.board.schemas import (
    BoardCategory,
    BoardItem,
    BoardState,
    BoardTelemetry,
    SelectionEvent,
)
from app.gaze.estimator import GazeTelemetry

logger = logging.getLogger("eyespeak.board.state_machine")


class SelectionStateMachine:
    """Explicit state machine coordinating gaze dwell priming and intentional blink confirmation."""

    def __init__(
        self,
        config: Optional[BoardConfig] = None,
        items: Optional[List[BoardItem]] = None,
    ):
        self.config = config or BoardConfig()
        self.items = items or get_default_board_items()
        self.active_category: BoardCategory = BoardCategory.NEEDS

        # State Variables
        self.state: BoardState = BoardState.IDLE
        self.active_item: Optional[BoardItem] = None

        # Timers & Counters
        self._dwell_start_time: Optional[float] = None
        self._ready_start_time: Optional[float] = None
        self._selected_start_time: Optional[float] = None
        self._last_selection_commit_time: float = 0.0

        # Message History
        self.composed_message: str = ""
        self.last_selection_event: Optional[SelectionEvent] = None

    def set_category(self, category: BoardCategory) -> None:
        """Switch active communication category and reload grid items."""
        self.active_category = category
        self.items = get_default_board_items(category)
        self.reset_dwell()
        logger.info("Switched communication board category to [%s].", category.value)

    def reset_dwell(self) -> None:
        """Reset active dwell progress and return to IDLE."""
        self.active_item = None
        self._dwell_start_time = None
        self._ready_start_time = None
        if self.state not in (BoardState.SELECTED, BoardState.ERROR):
            self.state = BoardState.IDLE

    def clear_message(self) -> None:
        """Clear the composed message buffer."""
        self.composed_message = ""
        self.last_selection_event = None

    def update(
        self,
        gaze: GazeTelemetry,
        blink_event: Optional[BlinkEvent] = None,
        current_time: Optional[float] = None,
    ) -> BoardTelemetry:
        """Advance the selection state machine by one time step.

        Args:
            gaze: Real-time gaze telemetry from GazeEstimator.
            blink_event: Intentional blink event from IntentionalBlinkDetector.
            current_time: Optional explicit timestamp for deterministic testing.

        Returns:
            BoardTelemetry with updated state, dwell progress, and active selection.
        """
        now = current_time if current_time is not None else time.perf_counter()

        # 1. Check Refractory Debounce Period
        in_debounce = (now - self._last_selection_commit_time) < self.config.post_selection_debounce_s

        # 2. Handle SELECTED State Hold Duration
        if self.state == BoardState.SELECTED:
            if self._selected_start_time and (now - self._selected_start_time) >= self.config.selection_hold_s:
                self.state = BoardState.IDLE
                self.active_item = None
                self._dwell_start_time = None
                self._ready_start_time = None

        # 3. Handle Lost Face / Tracking Error
        if not gaze.is_valid:
            if self.state != BoardState.SELECTED:
                self.state = BoardState.ERROR
                self.active_item = None
                self._dwell_start_time = None
                self._ready_start_time = None
            return self._build_telemetry(gaze, blink_event, now, dwell_progress=0.0)

        # 4. Find which item currently contains the gaze coordinates
        focused_item: Optional[BoardItem] = None
        if gaze.confidence >= self.config.min_gaze_confidence:
            for item in self.items:
                if item.contains_point(gaze.norm_x, gaze.norm_y):
                    focused_item = item
                    break

        # 5. Execute State Transitions
        dwell_progress = 0.0

        if in_debounce:
            # While in refractory debounce, maintain IDLE to avoid accidental multi-selection
            if self.state not in (BoardState.SELECTED,):
                self.state = BoardState.IDLE
                self.active_item = focused_item
            return self._build_telemetry(gaze, blink_event, now, dwell_progress=0.0)

        # --- Transition: No item focused or Gaze left previous item ---
        if focused_item is None:
            if self.state in (BoardState.GAZING, BoardState.DWELLING, BoardState.READY, BoardState.ERROR):
                self.state = BoardState.IDLE
                self.active_item = None
                self._dwell_start_time = None
                self._ready_start_time = None

        elif focused_item != self.active_item:
            # Gaze moved to a different item
            self.active_item = focused_item
            self.state = BoardState.GAZING
            self._dwell_start_time = now
            self._ready_start_time = None

        else:
            # Gaze is steady on the SAME active item
            if self.state in (BoardState.IDLE, BoardState.ERROR):
                self.state = BoardState.GAZING
                self._dwell_start_time = now

            elif self.state == BoardState.GAZING:
                self.state = BoardState.DWELLING
                if self._dwell_start_time is None:
                    self._dwell_start_time = now

            if self.state == BoardState.DWELLING:
                if self._dwell_start_time is not None:
                    elapsed = now - self._dwell_start_time
                    dwell_progress = min(1.0, elapsed / max(0.01, self.config.dwell_time_s))

                    if dwell_progress >= 1.0:
                        # Dwell completed -> Transition to READY (Armed, awaiting blink confirmation)
                        self.state = BoardState.READY
                        self._ready_start_time = now
                        logger.info("Item [%s] reached READY state. Awaiting blink confirmation...", self.active_item.label)

            if self.state == BoardState.READY:
                dwell_progress = 1.0

                # Check for Ready Timeout (patient decided not to blink)
                if self._ready_start_time and (now - self._ready_start_time) >= self.config.ready_timeout_s:
                    logger.info("Item [%s] READY window timed out.", self.active_item.label)
                    self.state = BoardState.GAZING
                    self._dwell_start_time = now
                    self._ready_start_time = None
                    dwell_progress = 0.0

                # Check for Intentional Blink Confirmation!
                elif blink_event is not None and blink_event.is_intentional:
                    if blink_event.confidence >= self.config.min_blink_confidence:
                        self._commit_selection(self.active_item, gaze, blink_event, now)

        # Build and return telemetry
        return self._build_telemetry(gaze, blink_event, now, dwell_progress=dwell_progress)

    def _commit_selection(
        self,
        item: BoardItem,
        gaze: GazeTelemetry,
        blink: BlinkEvent,
        now: float,
    ) -> None:
        """Commit confirmed selection of the active item."""
        self.state = BoardState.BLINK_CONFIRMATION
        logger.info("Intentional blink confirmed selection for [%s] (Blink Conf: %.2f)", item.label, blink.confidence)

        event = SelectionEvent(
            item_id=item.id,
            item_label=item.label,
            spoken_text=item.spoken_text,
            category=item.category,
            timestamp=now,
            gaze_confidence=gaze.confidence,
            blink_confidence=blink.confidence,
            is_emergency=item.is_emergency,
        )

        self.last_selection_event = event
        self.composed_message = item.spoken_text
        self.state = BoardState.SELECTED
        self._selected_start_time = now
        self._last_selection_commit_time = now

        # 3. Speak the confirmed message via TTS queue manager
        try:
            from app.tts import SpeechPriority, tts_manager
            priority = SpeechPriority.EMERGENCY if item.is_emergency else SpeechPriority.NORMAL
            tts_manager.speak(item.spoken_text, priority=priority)
        except Exception as e:
            logger.warning("TTS speech dispatch failed: %s", e)

        # 4. Save to Database and Broadcast to Caregiver Station via WebSocket
        try:
            from app.db.session import SessionLocal
            from app.db.repositories import message_repo
            from app.websocket import ws_manager
            import asyncio

            cat_str = item.category.name if hasattr(item.category, 'name') else str(item.category)
            
            with SessionLocal() as db:
                db_msg = message_repo.log_message(
                    db=db,
                    patient_id=1,
                    raw_text=item.label,
                    spoken_text=item.spoken_text,
                    category=cat_str,
                    trigger_type="dwell_blink",
                    is_emergency=item.is_emergency,
                    is_delivered_to_caregiver=True,
                    spoken_by_tts=True,
                )

            payload = {
                "type": "SELECTION_CONFIRMED" if not item.is_emergency else "EMERGENCY_ALERT",
                "item_label": item.label,
                "text": item.spoken_text,
                "spoken_text": item.spoken_text,
                "category": cat_str,
                "trigger_type": "dwell_blink",
                "is_emergency": item.is_emergency,
                "patient_id": 1,
                "timestamp": time.strftime("%H:%M:%S", time.localtime(now)),
            }

            try:
                loop = asyncio.get_running_loop()
                asyncio.run_coroutine_threadsafe(ws_manager.broadcast_to_caregivers(payload), loop)
            except RuntimeError:
                pass
        except Exception as e:
            logger.warning("DB/WebSocket selection commit error: %s", e)

    def _build_telemetry(
        self,
        gaze: GazeTelemetry,
        blink: Optional[BlinkEvent],
        now: float,
        dwell_progress: float,
    ) -> BoardTelemetry:
        """Construct full telemetry packet."""
        elapsed_dwell = (now - self._dwell_start_time) if self._dwell_start_time is not None else 0.0

        return BoardTelemetry(
            state=self.state,
            active_item=self.active_item,
            dwell_progress=round(dwell_progress, 3),
            dwell_elapsed_s=round(elapsed_dwell, 2),
            gaze_norm_x=gaze.norm_x,
            gaze_norm_y=gaze.norm_y,
            gaze_screen_x=gaze.screen_x,
            gaze_screen_y=gaze.screen_y,
            gaze_confidence=gaze.confidence,
            is_gaze_fixated=(gaze.fixation_state.value == "fixated"),
            is_blink_detected=blink.is_intentional if blink else False,
            blink_confidence=blink.confidence if blink else 0.0,
            ear=gaze.ear,
            current_composed_message=self.composed_message,
            last_selected_event=self.last_selection_event,
            timestamp=now,
        )
