"""Blink Visualizer: Real-time graphical HUD overlay for blink state and EAR metrics."""

from typing import Optional

import cv2
import numpy as np

from app.blink.schemas import BlinkState


class BlinkVisualizer:
    """Renders real-time blink indicators, EAR meters, and confirmation badges onto video frames."""

    def __init__(self):
        # Color definitions (BGR)
        self.COLOR_BG = (20, 20, 20)
        self.COLOR_BORDER = (0, 200, 255)
        self.COLOR_TEXT = (240, 240, 240)
        self.COLOR_MUTED = (160, 160, 160)
        self.COLOR_GREEN = (0, 255, 0)
        self.COLOR_AMBER = (0, 165, 255)
        self.COLOR_RED = (0, 0, 255)
        self.COLOR_CYAN = (255, 255, 0)

    def render(self, frame: np.ndarray, blink_state: BlinkState) -> np.ndarray:
        """Render blink telemetry HUD on top of the input video frame."""
        annotated = frame.copy()
        h, w = annotated.shape[:2]

        # Top-Right Telemetry HUD Box
        box_w, box_h = 360, 175
        x1 = w - box_w - 15
        y1 = 15
        x2 = x1 + box_w
        y2 = y1 + box_h

        # Semi-transparent background
        overlay = annotated.copy()
        cv2.rectangle(overlay, (x1, y1), (x2, y2), self.COLOR_BG, -1)
        cv2.addWeighted(overlay, 0.85, annotated, 0.15, 0, annotated)
        cv2.rectangle(annotated, (x1, y1), (x2, y2), self.COLOR_BORDER, 1)

        # 1. Header
        cv2.putText(annotated, "Blink & EAR Telemetry", (x1 + 12, y1 + 22), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (0, 220, 255), 1, cv2.LINE_AA)

        # 2. Big BLINK: YES / NO Badge
        badge_y = y1 + 34
        badge_h = 32
        if blink_state.is_intentional_blink_active:
            # Bright Green Active Intentional Blink Badge
            cv2.rectangle(annotated, (x1 + 10, badge_y), (x2 - 10, badge_y + badge_h), (0, 180, 0), -1)
            cv2.rectangle(annotated, (x1 + 10, badge_y), (x2 - 10, badge_y + badge_h), (0, 255, 0), 2)
            cv2.putText(
                annotated,
                f"BLINK: YES (INTENTIONAL {int(blink_state.confidence * 100)}%)",
                (x1 + 20, badge_y + 22),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 255, 255),
                2,
                cv2.LINE_AA,
            )
        elif blink_state.is_closed:
            # Amber Eye-Closing Progress Badge
            dur = blink_state.current_closure_duration_ms
            cv2.rectangle(annotated, (x1 + 10, badge_y), (x2 - 10, badge_y + badge_h), (0, 100, 200), -1)
            cv2.putText(
                annotated,
                f"EYES CLOSED ({int(dur)} ms)",
                (x1 + 35, badge_y + 22),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 255, 255),
                2,
                cv2.LINE_AA,
            )
        else:
            # Neutral / Ready State
            cv2.rectangle(annotated, (x1 + 10, badge_y), (x2 - 10, badge_y + badge_h), (40, 40, 40), -1)
            cv2.rectangle(annotated, (x1 + 10, badge_y), (x2 - 10, badge_y + badge_h), (70, 70, 70), 1)
            cv2.putText(
                annotated,
                "BLINK: NO  [Eyes Open]",
                (x1 + 35, badge_y + 22),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.52,
                (180, 180, 180),
                1,
                cv2.LINE_AA,
            )

        # 3. EAR Openness Metrics & Bar Graphs
        # Left Eye EAR
        bar_y1 = y1 + 80
        self._draw_ear_bar(annotated, x1 + 12, bar_y1, "Left EAR", blink_state.left_ear_smoothed)

        # Right Eye EAR
        bar_y2 = y1 + 104
        self._draw_ear_bar(annotated, x1 + 12, bar_y2, "Right EAR", blink_state.right_ear_smoothed)

        # Combined EAR & Closure Duration
        cv2.putText(
            annotated,
            f"Combined: {blink_state.combined_ear:.3f}",
            (x1 + 12, y1 + 138),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.44,
            self.COLOR_CYAN,
            1,
            cv2.LINE_AA,
        )

        last_dur = f"{blink_state.last_blink_event.duration_ms:.0f}ms" if blink_state.last_blink_event else "0ms"
        cv2.putText(
            annotated,
            f"Last Dur: {last_dur}",
            (x1 + 180, y1 + 138),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.44,
            self.COLOR_TEXT,
            1,
            cv2.LINE_AA,
        )

        # 4. Total Counters & Status
        cv2.putText(
            annotated,
            f"Intentional: {blink_state.total_intentional_blinks} | Involuntary: {blink_state.total_involuntary_blinks}",
            (x1 + 12, y1 + 160),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.40,
            self.COLOR_MUTED,
            1,
            cv2.LINE_AA,
        )

        return annotated

    def _draw_ear_bar(self, img: np.ndarray, x: int, y: int, label: str, ear_val: float) -> None:
        """Draw an EAR numerical label and horizontal fill meter."""
        # Text label
        cv2.putText(img, f"{label}: {ear_val:.3f}", (x, y + 10), cv2.FONT_HERSHEY_SIMPLEX, 0.42, self.COLOR_TEXT, 1, cv2.LINE_AA)

        # Bar background
        bar_x = x + 150
        bar_w = 175
        bar_h = 10
        cv2.rectangle(img, (bar_x, y), (bar_x + bar_w, y + bar_h), (50, 50, 50), -1)

        # Bar fill (clamped from 0.0 to 0.40 normal EAR range)
        fill_ratio = min(1.0, max(0.0, ear_val / 0.40))
        fill_w = int(bar_w * fill_ratio)

        fill_color = self.COLOR_GREEN if ear_val >= 0.25 else (self.COLOR_AMBER if ear_val >= 0.20 else self.COLOR_RED)
        if fill_w > 0:
            cv2.rectangle(img, (bar_x, y), (bar_x + fill_w, y + bar_h), fill_color, -1)

        # Threshold marker at 0.20 EAR
        thresh_x = int(bar_x + bar_w * (0.20 / 0.40))
        cv2.line(img, (thresh_x, y - 2), (thresh_x, y + bar_h + 2), (0, 0, 255), 1, cv2.LINE_AA)
