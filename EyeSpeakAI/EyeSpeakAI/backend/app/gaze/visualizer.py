"""Calibration Visualizer: Renders animated 9-point targets, dwell rings, and accuracy summaries."""

import math
import time
from typing import Optional

import cv2
import numpy as np

from app.gaze.engine import CalibrationEngine
from app.gaze.schemas import CalibrationState, GazeEstimationResult


class CalibrationVisualizer:
    """Renders animated calibration target points, dwell progress rings, and accuracy summaries."""

    def __init__(self):
        # Color Palette (BGR)
        self.COLOR_BG = (15, 18, 25)
        self.COLOR_GRID_LINES = (35, 40, 50)
        self.COLOR_TARGET_OUTER = (0, 200, 255)
        self.COLOR_TARGET_INNER = (0, 0, 255)
        self.COLOR_PROGRESS_RING = (0, 255, 0)
        self.COLOR_TEXT_PRIMARY = (245, 245, 245)
        self.COLOR_TEXT_MUTED = (160, 165, 175)
        self.COLOR_SUCCESS = (0, 220, 100)
        self.COLOR_GAZE_CURSOR = (255, 100, 0)

    def render(
        self,
        engine: CalibrationEngine,
        gaze_result: Optional[GazeEstimationResult] = None,
        screen_width: int = 1280,
        screen_height: int = 720,
    ) -> np.ndarray:
        """Render the complete calibration interface for the current state."""
        canvas = np.full((screen_height, screen_width, 3), self.COLOR_BG, dtype=np.uint8)

        # Draw subtle grid background
        self._draw_grid_lines(canvas, screen_width, screen_height)

        if engine.state == CalibrationState.IDLE:
            self._render_idle_screen(canvas, engine, screen_width, screen_height)
        elif engine.state in (CalibrationState.LEAD_IN, CalibrationState.FIXATING, CalibrationState.POINT_SUCCESS):
            self._render_target_screen(canvas, engine, screen_width, screen_height)
        elif engine.state == CalibrationState.COMPLETED:
            self._render_summary_screen(canvas, engine, gaze_result, screen_width, screen_height)
        elif engine.state == CalibrationState.CANCELLED:
            self._render_cancelled_screen(canvas, screen_width, screen_height)

        return canvas

    def _draw_grid_lines(self, img: np.ndarray, w: int, h: int) -> None:
        """Draw subtle background grid dividing screen into 3x3 sectors."""
        for x_ratio in (1 / 3, 2 / 3):
            x = int(w * x_ratio)
            cv2.line(img, (x, 0), (x, h), self.COLOR_GRID_LINES, 1, cv2.LINE_AA)
        for y_ratio in (1 / 3, 2 / 3):
            y = int(h * y_ratio)
            cv2.line(img, (0, y), (w, y), self.COLOR_GRID_LINES, 1, cv2.LINE_AA)

    def _render_idle_screen(self, img: np.ndarray, engine: CalibrationEngine, w: int, h: int) -> None:
        """Render welcoming screen before calibration begins."""
        # Title
        cv2.putText(img, "EyeSpeakAI - 9-Point Gaze Calibration", (w // 2 - 330, h // 2 - 80), cv2.FONT_HERSHEY_SIMPLEX, 0.95, (0, 220, 255), 2, cv2.LINE_AA)
        cv2.putText(img, "Personalized Eye Gaze Mapping for Locked-In Patients", (w // 2 - 270, h // 2 - 40), cv2.FONT_HERSHEY_SIMPLEX, 0.55, self.COLOR_TEXT_MUTED, 1, cv2.LINE_AA)

        # Instructions Box
        cv2.rectangle(img, (w // 2 - 320, h // 2), (w // 2 + 320, h // 2 + 130), (25, 30, 40), -1)
        cv2.rectangle(img, (w // 2 - 320, h // 2), (w // 2 + 320, h // 2 + 130), (60, 70, 90), 1)

        cv2.putText(img, "• You will look at 9 points across the screen in sequence.", (w // 2 - 300, h // 2 + 35), cv2.FONT_HERSHEY_SIMPLEX, 0.52, self.COLOR_TEXT_PRIMARY, 1, cv2.LINE_AA)
        cv2.putText(img, "• Keep your head still and focus your eyes on the center bullseye.", (w // 2 - 300, h // 2 + 65), cv2.FONT_HERSHEY_SIMPLEX, 0.52, self.COLOR_TEXT_PRIMARY, 1, cv2.LINE_AA)
        cv2.putText(img, "• The progress ring will fill up when your gaze is stable.", (w // 2 - 300, h // 2 + 95), cv2.FONT_HERSHEY_SIMPLEX, 0.52, self.COLOR_TEXT_PRIMARY, 1, cv2.LINE_AA)

        # Start prompt
        status_text = "Press [SPACE] to Begin Calibration  |  Press [q] to Exit"
        cv2.putText(img, status_text, (w // 2 - 250, h // 2 + 180), cv2.FONT_HERSHEY_SIMPLEX, 0.60, self.COLOR_SUCCESS, 2, cv2.LINE_AA)

        if engine.active_profile:
            cv2.putText(
                img,
                f"Existing Profile Active: {engine.active_profile.profile_id} (Quality: {engine.active_profile.quality.grade})",
                (w // 2 - 230, h - 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.45,
                self.COLOR_TEXT_MUTED,
                1,
                cv2.LINE_AA,
            )

    def _render_target_screen(self, img: np.ndarray, engine: CalibrationEngine, w: int, h: int) -> None:
        """Render active pulsing calibration target with dwell ring."""
        target = engine.current_target
        if not target:
            return

        tx = int(target.target_x * w)
        ty = int(target.target_y * h)

        # Top Banner Instructions
        cv2.rectangle(img, (0, 0), (w, 60), (20, 25, 35), -1)
        cv2.line(img, (0, 60), (w, 60), (50, 60, 80), 1)

        cv2.putText(
            img,
            f"Point {engine.current_target_number} of {engine.total_targets_count}: Look at the {target.name} target",
            (30, 38),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 220, 255),
            2,
            cv2.LINE_AA,
        )

        # Overall Progress Bar (Bottom)
        bar_h = 8
        prog_w = int(w * (engine.overall_progress_pct / 100.0))
        cv2.rectangle(img, (0, h - bar_h), (w, h), (30, 35, 45), -1)
        cv2.rectangle(img, (0, h - bar_h), (prog_w, h), self.COLOR_SUCCESS, -1)

        # Animated Target Rendering
        pulse = 0.5 + 0.5 * math.sin(time.perf_counter() * 6.0)
        outer_radius = int(32 + 6 * pulse)
        dwell_pct = engine.current_point_progress_pct

        # Outer pulsing halo
        cv2.circle(img, (tx, ty), outer_radius, (0, int(150 + 80 * pulse), 255), 1, cv2.LINE_AA)

        # Dwell progress arc (fills up clockwise 0 to 360 degrees)
        if dwell_pct > 0:
            angle = int((dwell_pct / 100.0) * 360)
            cv2.ellipse(img, (tx, ty), (24, 24), -90, 0, angle, self.COLOR_PROGRESS_RING, 3, cv2.LINE_AA)

        # Inner bullseye ring and center red dot
        cv2.circle(img, (tx, ty), 12, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.circle(img, (tx, ty), 4, self.COLOR_TARGET_INNER, -1, cv2.LINE_AA)

        # If point success, show green flash
        if engine.state == CalibrationState.POINT_SUCCESS:
            cv2.circle(img, (tx, ty), 36, self.COLOR_SUCCESS, 2, cv2.LINE_AA)
            cv2.putText(img, "CAPTURED!", (tx - 40, ty - 45), cv2.FONT_HERSHEY_SIMPLEX, 0.48, self.COLOR_SUCCESS, 2, cv2.LINE_AA)

    def _render_summary_screen(
        self,
        img: np.ndarray,
        engine: CalibrationEngine,
        gaze_result: Optional[GazeEstimationResult],
        w: int,
        h: int,
    ) -> None:
        """Render calibration accuracy evaluation summary and live gaze crosshair test."""
        profile = engine.active_profile
        if not profile:
            return

        # Top Banner
        cv2.rectangle(img, (0, 0), (w, 75), (20, 25, 35), -1)
        cv2.line(img, (0, 75), (w, 75), (50, 60, 80), 1)

        grade_color = self.COLOR_SUCCESS if profile.quality.grade in ("EXCELLENT", "GOOD") else (0, 165, 255)
        cv2.putText(img, "Calibration Completed Successfully!", (30, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.68, (0, 220, 255), 2, cv2.LINE_AA)
        cv2.putText(
            img,
            f"Quality: {profile.quality.grade}  |  RMSE: {profile.quality.rmse:.4f}  |  Mean Error: {profile.quality.mean_error_radius:.4f}",
            (30, 58),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.50,
            grade_color,
            1,
            cv2.LINE_AA,
        )

        # Draw 9 calibration points with accuracy tolerance circles
        for pt in profile.points_data:
            px = int(pt.target_screen_x * w)
            py = int(pt.target_screen_y * h)

            # Target position marker
            cv2.circle(img, (px, py), 6, (0, 200, 255), -1, cv2.LINE_AA)
            cv2.circle(img, (px, py), 22, (60, 70, 80), 1, cv2.LINE_AA)
            cv2.putText(img, pt.target_name, (px - 35, py + 22), cv2.FONT_HERSHEY_SIMPLEX, 0.38, self.COLOR_TEXT_MUTED, 1, cv2.LINE_AA)

        # Render Live Estimated Gaze Cursor (Real-Time Verification)
        if gaze_result and gaze_result.is_valid:
            gx = int(gaze_result.screen_x * w)
            gy = int(gaze_result.screen_y * h)

            # Glowing Gaze Crosshair
            cv2.circle(img, (gx, gy), 16, self.COLOR_GAZE_CURSOR, 2, cv2.LINE_AA)
            cv2.circle(img, (gx, gy), 4, (0, 255, 255), -1, cv2.LINE_AA)
            cv2.line(img, (gx - 24, gy), (gx + 24, gy), self.COLOR_GAZE_CURSOR, 1, cv2.LINE_AA)
            cv2.line(img, (gx, gy - 24), (gx, gy + 24), self.COLOR_GAZE_CURSOR, 1, cv2.LINE_AA)

            cv2.putText(
                img,
                f"Gaze Point: ({gaze_result.screen_x:.2f}, {gaze_result.screen_y:.2f}) Conf: {int(gaze_result.confidence * 100)}%",
                (gx + 20, gy - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.45,
                (0, 255, 255),
                1,
                cv2.LINE_AA,
            )

        # Bottom Controls
        cv2.putText(
            img,
            "[SPACE] Test Gaze Tracking  |  [R] Recalibrate  |  [q] Exit",
            (w // 2 - 220, h - 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.52,
            self.COLOR_SUCCESS,
            1,
            cv2.LINE_AA,
        )

    def _render_cancelled_screen(self, img: np.ndarray, w: int, h: int) -> None:
        """Render screen when calibration is aborted."""
        cv2.putText(img, "Calibration Cancelled", (w // 2 - 150, h // 2 - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.80, (0, 100, 255), 2, cv2.LINE_AA)
        cv2.putText(img, "Press [SPACE] or [R] to Restart  |  Press [q] to Exit", (w // 2 - 210, h // 2 + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.52, self.COLOR_TEXT_PRIMARY, 1, cv2.LINE_AA)
