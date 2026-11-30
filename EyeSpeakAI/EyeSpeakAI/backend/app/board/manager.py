"""Integrated Communication Manager coordinating Vision, Gaze, Blink, and Board State Machine."""

import logging
import time
from typing import Optional, Tuple

import numpy as np

from app.blink.config import BlinkConfig
from app.blink.detector import IntentionalBlinkDetector
from app.blink.schemas import BlinkEvent
from app.board.config import BoardConfig, get_default_board_items
from app.board.schemas import BoardCategory, BoardState, BoardTelemetry, SelectionEvent
from app.board.state_machine import SelectionStateMachine
from app.board.visualizer import BoardVisualizer
from app.gaze.estimator import GazeEstimator
from app.vision.pipeline import VisionPipeline
from app.vision.visualizer import VisionVisualizer

logger = logging.getLogger("eyespeak.board.manager")


class IntegratedCommunicationManager:
    """End-to-end coordinator integrating camera vision, gaze estimation, blink detection, and communication state machine."""

    def __init__(
        self,
        board_config: Optional[BoardConfig] = None,
        blink_config: Optional[BlinkConfig] = None,
        profile_path: Optional[str] = "patient_default.json",
        screen_width: int = 1280,
        screen_height: int = 720,
        movement_mode: bool = True,
    ):
        self.screen_width = screen_width
        self.screen_height = screen_height

        self.board_config = board_config or BoardConfig(
            screen_width=screen_width, screen_height=screen_height
        )
        self.blink_config = blink_config or BlinkConfig()

        # Core Subsystems
        self.vision_pipeline = VisionPipeline(
            visualizer=VisionVisualizer(show_eye_insets=False, show_hud=False)
        )
        self.blink_detector = IntentionalBlinkDetector(config=self.blink_config)
        self.gaze_estimator = GazeEstimator(
            profile_path=profile_path,
            screen_width=screen_width,
            screen_height=screen_height,
            movement_mode=movement_mode,
        )
        self.state_machine = SelectionStateMachine(
            config=self.board_config,
            items=get_default_board_items(BoardCategory.NEEDS),
        )
        self.visualizer = BoardVisualizer(config=self.board_config)

    def set_category(self, category: BoardCategory) -> None:
        """Switch active communication category."""
        self.state_machine.set_category(category)

    def reset_gaze_filter(self) -> None:
        """Reset gaze Kalman filter to center."""
        self.gaze_estimator.reset_filter()

    def process_frame(
        self,
        raw_frame: np.ndarray,
        fps: float = 30.0,
        current_time: Optional[float] = None,
    ) -> Tuple[BoardTelemetry, np.ndarray]:
        """Process live frame through Vision -> Blink -> Gaze -> State Machine -> Visualizer.

        Returns:
            Tuple[BoardTelemetry, np.ndarray]: Telemetry packet and rendered communication canvas.
        """
        now = current_time if current_time is not None else time.perf_counter()

        # 1. Vision Landmark Extraction
        vision_result, _ = self.vision_pipeline.process_frame(
            raw_frame,
            render_visualization=False,
            fps=fps,
        )

        # 2. Intentional Blink Detection
        blink_state = self.blink_detector.update(
            vision_result=vision_result,
            image_width=raw_frame.shape[1],
            image_height=raw_frame.shape[0],
            current_time=now,
        )
        blink_event = (
            blink_state.last_blink_event
            if (blink_state.is_intentional_blink_active and blink_state.last_blink_event and blink_state.last_blink_event.is_intentional)
            else None
        )

        # 3. Gaze Position Estimation
        gaze_telemetry = self.gaze_estimator.estimate(
            vision_result=vision_result,
            screen_width=self.screen_width,
            screen_height=self.screen_height,
            current_time=now,
        )

        # 4. Advance Selection State Machine
        board_telemetry = self.state_machine.update(
            gaze=gaze_telemetry,
            blink_event=blink_event,
            current_time=now,
        )

        # 5. Render Canvas
        rendered_canvas = self.visualizer.render(
            telemetry=board_telemetry,
            items=self.state_machine.items,
            active_category=self.state_machine.active_category,
            raw_frame=raw_frame,
            fps=fps,
            screen_width=self.screen_width,
            screen_height=self.screen_height,
        )

        return board_telemetry, rendered_canvas

    def close(self) -> None:
        """Release underlying vision resources."""
        self.vision_pipeline.close()
