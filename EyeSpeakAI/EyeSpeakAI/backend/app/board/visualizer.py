"""Board Visualizer: High-contrast clinical rendering of the patient communication interface."""

import math
import time
from typing import Optional

import cv2
import numpy as np

from app.board.config import BoardConfig
from app.board.schemas import BoardCategory, BoardItem, BoardState, BoardTelemetry


class BoardVisualizer:
    """Renders accessible communication cards, dwell progress rings, gaze crosshairs, and telemetry HUD."""

    def __init__(self, config: Optional[BoardConfig] = None):
        self.config = config or BoardConfig()

        # Color Palette (BGR)
        self.COLOR_BG = (12, 15, 22)
        self.COLOR_CARD_BG = (22, 28, 40)
        self.COLOR_CARD_BORDER = (50, 60, 80)
        self.COLOR_CARD_HOVER = (255, 200, 0)       # Sky blue/cyan
        self.COLOR_DWELL_RING = (0, 255, 170)       # Neon Green
        self.COLOR_READY_AMBER = (0, 200, 255)      # Amber / Golden
        self.COLOR_CONFIRMED_GREEN = (0, 230, 100)  # Emerald Green
        self.COLOR_EMERGENCY_RED = (40, 40, 240)    # Intense Red

        self.COLOR_TEXT_PRIMARY = (250, 250, 250)
        self.COLOR_TEXT_MUTED = (160, 165, 175)

    def render(
        self,
        telemetry: BoardTelemetry,
        items: list[BoardItem],
        active_category: BoardCategory,
        raw_frame: Optional[np.ndarray] = None,
        fps: float = 30.0,
        screen_width: int = 1280,
        screen_height: int = 720,
    ) -> np.ndarray:
        """Render complete communication screen canvas."""
        canvas = np.full((screen_height, screen_width, 3), self.COLOR_BG, dtype=np.uint8)

        # 1. Render Top Header & Category Tabs
        self._render_header(canvas, active_category, screen_width)

        # 2. Render Active Composed Message Banner
        self._render_message_banner(canvas, telemetry, screen_width)

        # 3. Render 2x3 Grid Cards
        self._render_cards_grid(canvas, items, telemetry, screen_width, screen_height)

        # 4. Render Telemetry HUD Bar (Bottom)
        self._render_telemetry_hud(canvas, telemetry, fps, screen_width, screen_height)

        # 5. Render PiP Mini Webcam Preview (Bottom-Left)
        if raw_frame is not None:
            self._render_mini_cam(canvas, raw_frame, screen_width, screen_height)

        # 6. Render Real-Time Assistive Gaze Cursor
        self._render_gaze_cursor(canvas, telemetry, screen_width, screen_height)

        return canvas

    def _render_header(self, canvas: np.ndarray, active_cat: BoardCategory, w: int) -> None:
        """Render top title bar and category navigation tabs."""
        # Top banner background
        cv2.rectangle(canvas, (0, 0), (w, 55), (18, 22, 32), -1)
        cv2.line(canvas, (0, 55), (w, 55), (45, 55, 75), 1)

        # Logo & App Title
        cv2.putText(canvas, "EyeSpeakAI", (25, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 220, 255), 2, cv2.LINE_AA)

        # Category Tabs
        cats = [
            (BoardCategory.NEEDS, "1: NEEDS (Daily)"),
            (BoardCategory.HEALTH, "2: HEALTH (Physical)"),
            (BoardCategory.COMMUNICATION, "3: SPEECH (Quick)"),
            (BoardCategory.EMERGENCY, "4: EMERGENCY"),
        ]

        tab_start_x = 240
        tab_w = 230
        for i, (cat_enum, label) in enumerate(cats):
            tx = tab_start_x + i * (tab_w + 12)
            if tx + tab_w > w - 20:
                break

            is_active = active_cat == cat_enum
            is_emergency = cat_enum == BoardCategory.EMERGENCY

            if is_active:
                bg_col = (0, 80, 200) if is_emergency else (180, 100, 0)
                border_col = (0, 120, 255) if is_emergency else (255, 180, 0)
                text_col = (255, 255, 255)
            else:
                bg_col = (30, 20, 25) if is_emergency else (25, 30, 42)
                border_col = (80, 40, 50) if is_emergency else (45, 55, 70)
                text_col = (200, 150, 160) if is_emergency else self.COLOR_TEXT_MUTED

            cv2.rectangle(canvas, (tx, 10), (tx + tab_w, 46), bg_col, -1)
            cv2.rectangle(canvas, (tx, 10), (tx + tab_w, 46), border_col, 2 if is_active else 1)
            cv2.putText(canvas, label, (tx + 16, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.45, text_col, 2 if is_active else 1, cv2.LINE_AA)

    def _render_message_banner(self, canvas: np.ndarray, telem: BoardTelemetry, w: int) -> None:
        """Render active composed phrase box."""
        banner_y = 65
        banner_h = 60

        is_emergency = telem.last_selected_event and telem.last_selected_event.is_emergency
        is_selected = telem.state == BoardState.SELECTED

        if is_emergency:
            bg_col = (20, 20, 80)
            border_col = self.COLOR_EMERGENCY_RED
            prefix = "EMERGENCY ALERT: "
        elif is_selected:
            bg_col = (20, 50, 30)
            border_col = self.COLOR_CONFIRMED_GREEN
            prefix = "CONFIRMED: "
        elif telem.current_composed_message:
            bg_col = (30, 38, 52)
            border_col = (0, 200, 255)
            prefix = "ACTIVE PHRASE: "
        else:
            bg_col = (20, 24, 34)
            border_col = (45, 55, 75)
            prefix = "READY: "

        cv2.rectangle(canvas, (20, banner_y), (w - 20, banner_y + banner_h), bg_col, -1)
        cv2.rectangle(canvas, (20, banner_y), (w - 20, banner_y + banner_h), border_col, 2)

        msg_text = prefix + (telem.current_composed_message or "Look at any card to begin dwell...")
        cv2.putText(canvas, msg_text, (40, banner_y + 38), cv2.FONT_HERSHEY_SIMPLEX, 0.65, self.COLOR_TEXT_PRIMARY, 2, cv2.LINE_AA)

    def _render_cards_grid(
        self,
        canvas: np.ndarray,
        items: list[BoardItem],
        telem: BoardTelemetry,
        w: int,
        h: int,
    ) -> None:
        """Render 2x3 cards with dynamic visual states: IDLE, GAZING, DWELLING, READY, SELECTED."""
        for item in items:
            px_min_x = int(item.rect[0] * w)
            px_min_y = int(item.rect[1] * h)
            px_max_x = int(item.rect[2] * w)
            px_max_y = int(item.rect[3] * h)

            is_active = telem.active_item and (telem.active_item.id == item.id)

            # Determine Card Border and Background colors
            if is_active:
                if telem.state == BoardState.SELECTED:
                    border_col = self.COLOR_CONFIRMED_GREEN
                    bg_col = (30, 70, 40)
                    border_thick = 4
                elif telem.state == BoardState.READY:
                    # Pulsing amber glow
                    pulse = 0.5 + 0.5 * math.sin(time.perf_counter() * 10.0)
                    border_col = (0, int(150 + 100 * pulse), 255)
                    bg_col = (40, 50, 70)
                    border_thick = 4
                elif telem.state in (BoardState.DWELLING, BoardState.GAZING):
                    border_col = self.COLOR_CARD_HOVER
                    bg_col = (30, 40, 55)
                    border_thick = 3
                else:
                    border_col = self.COLOR_CARD_BORDER
                    bg_col = self.COLOR_CARD_BG
                    border_thick = 2
            else:
                border_col = (30, 30, 160) if item.is_emergency else self.COLOR_CARD_BORDER
                bg_col = (35, 20, 25) if item.is_emergency else self.COLOR_CARD_BG
                border_thick = 2

            # Draw Card Body
            cv2.rectangle(canvas, (px_min_x, px_min_y), (px_max_x, px_max_y), bg_col, -1)
            cv2.rectangle(canvas, (px_min_x, px_min_y), (px_max_x, px_max_y), border_col, border_thick)

            # Card Text Label (Large centered)
            center_x = (px_min_x + px_max_x) // 2
            center_y = (px_min_y + px_max_y) // 2

            cv2.putText(
                canvas,
                item.label,
                (center_x - len(item.label) * 9, center_y - 8),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.78,
                (255, 255, 255) if not item.is_emergency else (150, 150, 255),
                2,
                cv2.LINE_AA,
            )

            # Subtle spoken subtitle
            sub_text = item.spoken_text[:34] + ("..." if len(item.spoken_text) > 34 else "")
            cv2.putText(
                canvas,
                sub_text,
                (px_min_x + 16, px_max_y - 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.40,
                self.COLOR_TEXT_MUTED,
                1,
                cv2.LINE_AA,
            )

            # --- DWELL PROGRESS INDICATOR (Clockwise Arc & Bottom Fill Bar) ---
            if is_active and telem.state == BoardState.DWELLING:
                prog = telem.dwell_progress
                # Bottom fill bar
                bar_h = 6
                bar_w = int((px_max_x - px_min_x) * prog)
                cv2.rectangle(canvas, (px_min_x, px_max_y - bar_h), (px_min_x + bar_w, px_max_y), self.COLOR_DWELL_RING, -1)

                # Circular Dwell Progress Arc (Top-Right of card)
                arc_cx = px_max_x - 30
                arc_cy = px_min_y + 30
                angle = int(prog * 360)
                cv2.circle(canvas, (arc_cx, arc_cy), 16, (60, 70, 80), 2, cv2.LINE_AA)
                cv2.ellipse(canvas, (arc_cx, arc_cy), (16, 16), -90, 0, angle, self.COLOR_DWELL_RING, 3, cv2.LINE_AA)

            # --- READY BADGE: "BLINK TO CONFIRM" ---
            elif is_active and telem.state == BoardState.READY:
                badge_w, badge_h = 160, 26
                bx = center_x - badge_w // 2
                by = px_min_y + 12
                cv2.rectangle(canvas, (bx, by), (bx + badge_w, by + badge_h), (0, 160, 255), -1)
                cv2.putText(canvas, "[BLINK TO CONFIRM]", (bx + 12, by + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (10, 10, 10), 2, cv2.LINE_AA)

            # --- SELECTED BADGE: "CONFIRMED!" ---
            elif is_active and telem.state == BoardState.SELECTED:
                badge_w, badge_h = 140, 26
                bx = center_x - badge_w // 2
                by = px_min_y + 12
                cv2.rectangle(canvas, (bx, by), (bx + badge_w, by + badge_h), self.COLOR_CONFIRMED_GREEN, -1)
                cv2.putText(canvas, "CONFIRMED!", (bx + 24, by + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (10, 10, 10), 2, cv2.LINE_AA)

    def _render_telemetry_hud(self, canvas: np.ndarray, telem: BoardTelemetry, fps: float, w: int, h: int) -> None:
        """Render bottom status telemetry HUD bar."""
        hud_y = h - 45
        cv2.rectangle(canvas, (0, hud_y), (w, h), (18, 22, 30), -1)
        cv2.line(canvas, (0, hud_y), (w, hud_y), (45, 55, 75), 1)

        # State Machine Badge
        state_str = f"STATE: {telem.state.value.upper()}"
        if telem.state == BoardState.READY:
            state_col = (0, 200, 255)  # Amber
        elif telem.state == BoardState.SELECTED:
            state_col = self.COLOR_CONFIRMED_GREEN
        elif telem.state == BoardState.DWELLING:
            state_col = self.COLOR_DWELL_RING
        elif telem.state == BoardState.ERROR:
            state_col = (0, 0, 255)
        else:
            state_col = (200, 200, 200)

        cv2.putText(canvas, state_str, (20, hud_y + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.52, state_col, 2, cv2.LINE_AA)

        # Gaze & Blink Telemetry
        gaze_info = f"Gaze: ({telem.gaze_norm_x:.2f}, {telem.gaze_norm_y:.2f}) Conf: {int(telem.gaze_confidence * 100)}%"
        cv2.putText(canvas, gaze_info, (280, hud_y + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (220, 220, 220), 1, cv2.LINE_AA)

        blink_info = f"EAR: {telem.ear:.2f} | Blink Conf: {int(telem.blink_confidence * 100)}%"
        cv2.putText(canvas, blink_info, (640, hud_y + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (220, 220, 220), 1, cv2.LINE_AA)

        # FPS
        cv2.putText(canvas, f"FPS: {fps:.1f}", (w - 110, hud_y + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0, 220, 255), 1, cv2.LINE_AA)

    def _render_mini_cam(self, canvas: np.ndarray, raw_frame: np.ndarray, w: int, h: int) -> None:
        """Render Picture-in-Picture webcam inset."""
        cam_w, cam_h = 140, 80
        cam_mini = cv2.resize(raw_frame, (cam_w, cam_h), interpolation=cv2.INTER_LINEAR)
        cv2.rectangle(cam_mini, (0, 0), (cam_w - 1, cam_h - 1), (0, 200, 255), 1)
        canvas[h - cam_h - 55 : h - 55, 20 : 20 + cam_w] = cam_mini

    def _render_gaze_cursor(self, canvas: np.ndarray, telem: BoardTelemetry, w: int, h: int) -> None:
        """Render glowing assistive gaze cursor crosshair."""
        gx = telem.gaze_screen_x
        gy = telem.gaze_screen_y

        if telem.state == BoardState.READY:
            cur_col = self.COLOR_READY_AMBER
        elif telem.state == BoardState.SELECTED:
            cur_col = self.COLOR_CONFIRMED_GREEN
        elif telem.state == BoardState.DWELLING:
            cur_col = self.COLOR_DWELL_RING
        else:
            cur_col = (255, 180, 0)

        # Crosshair and reticle
        cv2.circle(canvas, (gx, gy), 18, cur_col, 2, cv2.LINE_AA)
        cv2.circle(canvas, (gx, gy), 4, (255, 255, 255), -1, cv2.LINE_AA)
        cv2.line(canvas, (gx - 26, gy), (gx + 26, gy), cur_col, 1, cv2.LINE_AA)
        cv2.line(canvas, (gx, gy - 26), (gx, gy + 26), cur_col, 1, cv2.LINE_AA)
