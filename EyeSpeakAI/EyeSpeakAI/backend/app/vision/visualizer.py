"""Vision Visualizer: High-visibility clinical and diagnostic landmark overlay engine."""

from typing import Optional, Tuple

import cv2
import numpy as np

from app.vision.schemas import EyeLandmarks, FaceLandmarksResult, IrisLandmarks


class VisionVisualizer:
    """Renders high-visibility eye contours, iris markers, and telemetry onto video frames."""

    def __init__(
        self,
        show_eye_contours: bool = True,
        show_iris: bool = True,
        show_face_box: bool = True,
        show_eye_insets: bool = True,
        show_hud: bool = True,
    ):
        self.show_eye_contours = show_eye_contours
        self.show_iris = show_iris
        self.show_face_box = show_face_box
        self.show_eye_insets = show_eye_insets
        self.show_hud = show_hud

        # Color Palette (BGR)
        self.COLOR_EYE_CONTOUR = (255, 215, 0)      # Cyan / Sky Gold
        self.COLOR_EYE_CORNERS = (0, 255, 255)      # Yellow
        self.COLOR_IRIS_CENTER = (0, 0, 255)        # Bright Red
        self.COLOR_IRIS_RING = (0, 255, 128)        # Neon Emerald Green
        self.COLOR_FACE_BOX = (100, 100, 100)       # Muted Gray
        self.COLOR_TEXT_PRIMARY = (255, 255, 255)   # White
        self.COLOR_SUCCESS = (0, 255, 0)            # Green
        self.COLOR_WARNING = (0, 165, 255)          # Amber / Orange

    def render(
        self,
        frame: np.ndarray,
        result: FaceLandmarksResult,
        fps: float = 0.0,
    ) -> np.ndarray:
        """Render all enabled visual overlays onto the input frame.

        Args:
            frame: OpenCV BGR image frame.
            result: Extracted FaceLandmarksResult.
            fps: Current real-time camera/processing FPS.

        Returns:
            Annotated BGR frame copy.
        """
        annotated = frame.copy()
        h, w = annotated.shape[:2]

        if result.face_detected:
            # 1. Draw Face Bounding Box
            if self.show_face_box and result.face_bounding_box_px:
                x1, y1, x2, y2 = result.face_bounding_box_px
                cv2.rectangle(annotated, (x1, y1), (x2, y2), self.COLOR_FACE_BOX, 1, cv2.LINE_AA)

            # 2. Draw Left & Right Eye Contours
            if self.show_eye_contours:
                if result.left_eye:
                    self._draw_eye_contour(annotated, result.left_eye, w, h)
                if result.right_eye:
                    self._draw_eye_contour(annotated, result.right_eye, w, h)

            # 3. Draw Left & Right Iris Markers
            if self.show_iris:
                if result.left_iris:
                    self._draw_iris(annotated, result.left_iris)
                if result.right_iris:
                    self._draw_iris(annotated, result.right_iris)

            # 4. Draw Zoomed Eye Insets (Picture-in-Picture)
            if self.show_eye_insets and result.left_eye and result.right_eye:
                self._draw_eye_insets(annotated, frame, result.left_eye, result.right_eye)

        # 5. Draw Telemetry HUD
        if self.show_hud:
            self._draw_hud(annotated, result, fps)

        return annotated

    def _draw_eye_contour(self, img: np.ndarray, eye: EyeLandmarks, w: int, h: int) -> None:
        """Draw smooth eye contour polyline and corner anchor points."""
        pts = [lm.to_pixel(w, h) for lm in eye.contour_landmarks]
        if len(pts) >= 3:
            pts_arr = np.array(pts, dtype=np.int32).reshape((-1, 1, 2))
            cv2.polylines(img, [pts_arr], isClosed=True, color=self.COLOR_EYE_CONTOUR, thickness=1, lineType=cv2.LINE_AA)

        # Draw canthi (corners)
        inner_px = eye.inner_canthus.to_pixel(w, h)
        outer_px = eye.outer_canthus.to_pixel(w, h)
        cv2.circle(img, inner_px, 2, self.COLOR_EYE_CORNERS, -1, cv2.LINE_AA)
        cv2.circle(img, outer_px, 2, self.COLOR_EYE_CORNERS, -1, cv2.LINE_AA)

    def _draw_iris(self, img: np.ndarray, iris: IrisLandmarks) -> None:
        """Draw iris center dot with crosshair and perimeter ring."""
        cx, cy = iris.center_px
        radius = int(round(iris.radius_px))

        # Iris boundary circle
        cv2.circle(img, (cx, cy), max(2, radius), self.COLOR_IRIS_RING, 1, cv2.LINE_AA)

        # Iris center dot
        cv2.circle(img, (cx, cy), 2, self.COLOR_IRIS_CENTER, -1, cv2.LINE_AA)

        # Crosshairs
        cv2.line(img, (cx - 4, cy), (cx + 4, cy), self.COLOR_IRIS_CENTER, 1, cv2.LINE_AA)
        cv2.line(img, (cx, cy - 4), (cx, cy + 4), self.COLOR_IRIS_CENTER, 1, cv2.LINE_AA)

    def _draw_eye_insets(
        self, img: np.ndarray, orig_img: np.ndarray, left_eye: EyeLandmarks, right_eye: EyeLandmarks
    ) -> None:
        """Render Picture-in-Picture zoomed crops of both eyes in the bottom-right corner."""
        inset_w, inset_h = 100, 55
        h, w = img.shape[:2]

        def get_cropped_eye(eye: EyeLandmarks) -> Optional[np.ndarray]:
            x1, y1, x2, y2 = eye.bounding_box_px
            if x2 <= x1 or y2 <= y1 or x1 < 0 or y1 < 0 or x2 > w or y2 > h:
                return None
            crop = orig_img[y1:y2, x1:x2]
            if crop.size == 0:
                return None
            return cv2.resize(crop, (inset_w, inset_h), interpolation=cv2.INTER_LINEAR)

        left_crop = get_cropped_eye(left_eye)
        right_crop = get_cropped_eye(right_eye)

        if left_crop is not None and right_crop is not None:
            # Bottom Right Placement
            bg_x1 = w - (inset_w * 2 + 30)
            bg_y1 = h - (inset_h + 30)

            # Draw background panel
            cv2.rectangle(img, (bg_x1, bg_y1), (w - 10, h - 10), (25, 25, 25), -1)
            cv2.rectangle(img, (bg_x1, bg_y1), (w - 10, h - 10), (80, 80, 80), 1)

            # Insert Left Eye Crop
            l_x = bg_x1 + 10
            l_y = bg_y1 + 15
            img[l_y : l_y + inset_h, l_x : l_x + inset_w] = left_crop
            cv2.putText(img, "Left Eye", (l_x, l_y - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (200, 200, 200), 1, cv2.LINE_AA)

            # Insert Right Eye Crop
            r_x = l_x + inset_w + 10
            r_y = l_y
            img[r_y : r_y + inset_h, r_x : r_x + inset_w] = right_crop
            cv2.putText(img, "Right Eye", (r_x, r_y - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (200, 200, 200), 1, cv2.LINE_AA)

    def _draw_hud(self, img: np.ndarray, result: FaceLandmarksResult, fps: float) -> None:
        """Draw top-left telemetry HUD and tracking status."""
        # Top panel
        cv2.rectangle(img, (10, 10), (350, 115), (20, 20, 20), -1)
        cv2.rectangle(img, (10, 10), (350, 115), (0, 200, 255), 1)

        # Title
        cv2.putText(img, "EyeSpeakAI - Step 2 Vision Engine", (20, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (0, 220, 255), 1, cv2.LINE_AA)

        # FPS & Inference Latency
        fps_color = self.COLOR_SUCCESS if fps >= 25 else (self.COLOR_WARNING if fps >= 15 else (0, 0, 255))
        cv2.putText(img, f"FPS: {fps:.1f}  |  Latency: {result.processing_time_ms:.1f}ms", (20, 56), cv2.FONT_HERSHEY_SIMPLEX, 0.55, fps_color, 1, cv2.LINE_AA)

        # Face Tracking Status Indicator
        if result.face_detected:
            status_text = "Tracking Face [Active]"
            status_color = self.COLOR_SUCCESS
            iris_status = "Iris: OK" if (result.left_iris and result.right_iris) else "Iris: Tracking..."
        else:
            status_text = "No Face Detected - Align Face"
            status_color = self.COLOR_WARNING
            iris_status = "Iris: Inactive"

        # Status Circle Indicator
        cv2.circle(img, (26, 80), 5, status_color, -1, cv2.LINE_AA)
        cv2.putText(img, status_text, (38, 84), cv2.FONT_HERSHEY_SIMPLEX, 0.48, status_color, 1, cv2.LINE_AA)

        # Iris / Eye Status
        cv2.putText(img, f"Left/Right Eyes: OK  |  {iris_status}", (20, 104), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (180, 180, 180), 1, cv2.LINE_AA)
