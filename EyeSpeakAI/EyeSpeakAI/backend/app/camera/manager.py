"""CameraManager: Reliable, thread-safe real-time webcam capture engine."""

import logging
import platform
import threading
import time
from collections import deque
from typing import Deque, List, Optional, Tuple

import cv2
import numpy as np

# Suppress low-level OpenCV C++ backend scanning warnings
try:
    cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_ERROR)
except Exception:
    pass

from app.camera.config import CameraConfig, CameraDeviceInfo, FrameMetadata
from app.camera.exceptions import (
    CameraBusyError,
    CameraCaptureError,
    CameraError,
    CameraInitializationError,
    CameraNotFoundError,
    CameraPermissionError,
)

logger = logging.getLogger("eyespeak.camera")


class CameraManager:
    """Manages webcam capture lifecycle, continuous frame polling, and FPS estimation.

    Runs frame acquisition in a dedicated background worker thread to eliminate
    buffer lag and prevent UI/application blocking.
    """

    def __init__(self, config: Optional[CameraConfig] = None):
        self.config = config or CameraConfig()
        self._cap: Optional[cv2.VideoCapture] = None
        self._lock = threading.Lock()
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()

        # Frame storage & state
        self._latest_frame: Optional[np.ndarray] = None
        self._frame_count: int = 0
        self._last_frame_time: float = 0.0
        self._is_opened: bool = False
        self._is_running: bool = False
        self._consecutive_failures: int = 0

        # FPS calculation: rolling window of recent frame timestamps
        self._fps_window: Deque[float] = deque(maxlen=30)
        self._current_fps: float = 0.0

        # Resolved actual hardware settings
        self.actual_width: int = 0
        self.actual_height: int = 0
        self.actual_fps: float = 0.0

    @classmethod
    def get_preferred_backend(cls) -> int:
        """Return the optimal OpenCV video capture backend for the current OS."""
        if platform.system() == "Windows":
            return cv2.CAP_DSHOW
        elif platform.system() == "Linux":
            return cv2.CAP_V4L2
        elif platform.system() == "Darwin":
            return cv2.CAP_AVFOUNDATION
        return cv2.CAP_ANY

    @classmethod
    def list_available_cameras(cls, max_to_probe: int = 6) -> List[CameraDeviceInfo]:
        """Scan and detect available camera devices on the host system.

        Args:
            max_to_probe: Maximum number of device indices to test.

        Returns:
            List of detected CameraDeviceInfo instances.
        """
        detected: List[CameraDeviceInfo] = []
        backend = cls.get_preferred_backend()
        backend_name = "DirectShow (Windows)" if platform.system() == "Windows" else "Default"

        logger.info("Scanning for connected camera devices (probing indices 0 to %d)...", max_to_probe - 1)

        for index in range(max_to_probe):
            try:
                cap = cv2.VideoCapture(index, backend)
                if cap.isOpened():
                    # Attempt a test frame read to ensure it's not locked/busy
                    ret, frame = cap.read()
                    if ret and frame is not None:
                        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                        device_info = CameraDeviceInfo(
                            index=index,
                            name=f"Camera Device {index}",
                            is_available=True,
                            backend_name=backend_name,
                            default_resolution=(w, h),
                        )
                        detected.append(device_info)
                        logger.info("Detected accessible camera at index %d (Resolution: %dx%d)", index, w, h)
                    else:
                        logger.warning("Camera index %d is opened but cannot capture frames (may be busy or permission restricted).", index)
                    cap.release()
                else:
                    cap.release()
            except Exception as e:
                logger.debug("Error probing camera index %d: %s", index, str(e))

        if not detected:
            logger.warning("No accessible camera devices found on system.")

        return detected

    def open(self, camera_index: Optional[int] = None) -> bool:
        """Open the camera hardware device and configure properties.

        Args:
            camera_index: Optional override for camera index.

        Raises:
            CameraNotFoundError: If camera device does not exist.
            CameraPermissionError: If camera cannot be opened due to permission or busy state.
        """
        if camera_index is not None:
            self.config.camera_index = camera_index

        index = self.config.camera_index
        backend = self.config.backend if self.config.backend is not None else self.get_preferred_backend()

        logger.info("Opening camera device index %d (backend=%s)...", index, backend)

        try:
            self._cap = cv2.VideoCapture(index, backend)
        except Exception as e:
            raise CameraPermissionError(f"Operating system rejected camera access for index {index}: {e}", index) from e

        if not self._cap or not self._cap.isOpened():
            raise CameraNotFoundError(
                f"Camera device with index {index} could not be opened. "
                "Ensure a webcam is plugged in and not in use by another application.",
                camera_index=index,
            )

        # Apply desired resolution and hardware frame rate
        try:
            self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.config.width)
            self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.config.height)
            self._cap.set(cv2.CAP_PROP_FPS, self.config.target_fps)
            # Set internal buffer to 1 frame to avoid latency
            self._cap.set(cv2.CAP_PROP_BUFFERSIZE, self.config.buffer_size)
        except Exception as e:
            logger.warning("Failed setting some camera properties: %s", e)

        # Read back actual resolution
        self.actual_width = int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.actual_height = int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.actual_fps = float(self._cap.get(cv2.CAP_PROP_FPS))

        # Test initial frame
        ret, test_frame = self._cap.read()
        if not ret or test_frame is None:
            self._cap.release()
            self._cap = None
            raise CameraBusyError(
                f"Camera {index} was opened but failed to capture initial frame. "
                "Check camera permissions in Windows Settings -> Privacy -> Camera.",
                camera_index=index,
            )

        with self._lock:
            self._latest_frame = test_frame.copy()
            self._is_opened = True

        logger.info(
            "Camera %d opened successfully. Active resolution: %dx%d (Target FPS: %d)",
            index,
            self.actual_width,
            self.actual_height,
            self.config.target_fps,
        )
        return True

    def start(self) -> None:
        """Start the background frame capture worker thread."""
        if not self._is_opened or self._cap is None:
            self.open()

        if self._is_running:
            logger.warning("Camera capture thread is already running.")
            return

        self._stop_event.clear()
        self._consecutive_failures = 0
        self._fps_window.clear()
        self._is_running = True

        self._thread = threading.Thread(target=self._capture_loop, name="CameraCaptureWorker", daemon=True)
        self._thread.start()
        logger.info("Camera background capture worker thread started.")

    def _capture_loop(self) -> None:
        """Continuous frame acquisition loop running on background thread."""
        while not self._stop_event.is_set():
            if self._cap is None or not self._cap.isOpened():
                logger.error("Camera device became disconnected in capture loop.")
                break

            ret, frame = self._cap.read()
            now = time.perf_counter()

            if ret and frame is not None:
                self._consecutive_failures = 0
                with self._lock:
                    self._latest_frame = frame
                    self._frame_count += 1
                    self._last_frame_time = now

                    # Update rolling FPS calculation
                    self._fps_window.append(now)
                    if len(self._fps_window) >= 2:
                        duration = self._fps_window[-1] - self._fps_window[0]
                        if duration > 0:
                            self._current_fps = (len(self._fps_window) - 1) / duration
            else:
                self._consecutive_failures += 1
                logger.warning("Failed to grab frame (consecutive failure count: %d)", self._consecutive_failures)
                if self._consecutive_failures >= 30:
                    logger.error("Max consecutive capture failures reached. Halting capture loop.")
                    break
                time.sleep(0.01)

        self._is_running = False

    def read_frame(self) -> Tuple[bool, Optional[np.ndarray], FrameMetadata]:
        """Retrieve the latest captured frame and its metadata without blocking.

        Returns:
            Tuple of (success: bool, frame: Optional[np.ndarray], metadata: FrameMetadata)
        """
        with self._lock:
            if self._latest_frame is None or not self._is_opened:
                metadata = FrameMetadata(
                    timestamp=0.0,
                    frame_number=self._frame_count,
                    fps=0.0,
                    width=self.actual_width,
                    height=self.actual_height,
                    is_valid=False,
                )
                return False, None, metadata

            frame_copy = self._latest_frame.copy()
            metadata = FrameMetadata(
                timestamp=self._last_frame_time,
                frame_number=self._frame_count,
                fps=self._current_fps,
                width=frame_copy.shape[1],
                height=frame_copy.shape[0],
                is_valid=True,
            )
            return True, frame_copy, metadata

    def get_fps(self) -> float:
        """Return the current measured real-time FPS."""
        with self._lock:
            return round(self._current_fps, 1)

    def is_running(self) -> bool:
        """Check if background capture thread is currently running."""
        return self._is_running

    def is_opened(self) -> bool:
        """Check if camera device handle is opened."""
        return self._is_opened and self._cap is not None and self._cap.isOpened()

    def draw_telemetry_overlay(
        self,
        frame: np.ndarray,
        fps: Optional[float] = None,
        extra_status: Optional[str] = None,
    ) -> np.ndarray:
        """Draw an on-screen display (OSD) HUD overlay showing FPS, Resolution, and Camera index.

        Args:
            frame: BGR frame to annotate.
            fps: Optional explicit FPS value; uses current rolling FPS if None.
            extra_status: Optional extra status message to render.

        Returns:
            Annotated frame.
        """
        annotated = frame.copy()
        current_fps = fps if fps is not None else self.get_fps()
        h, w = annotated.shape[:2]

        # Top banner background
        cv2.rectangle(annotated, (10, 10), (320, 95), (20, 20, 20), -1)
        cv2.rectangle(annotated, (10, 10), (320, 95), (0, 200, 255), 1)

        # Title
        cv2.putText(annotated, "EyeSpeakAI - Camera Feed", (20, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 220, 255), 1, cv2.LINE_AA)

        # FPS indicator (green if >= 25, yellow if >= 15, red if < 15)
        fps_color = (0, 255, 0) if current_fps >= 25 else ((0, 255, 255) if current_fps >= 15 else (0, 0, 255))
        cv2.putText(annotated, f"FPS: {current_fps:.1f}", (20, 56), cv2.FONT_HERSHEY_SIMPLEX, 0.65, fps_color, 2, cv2.LINE_AA)

        # Resolution & Camera Index
        cv2.putText(
            annotated,
            f"Cam: #{self.config.camera_index} | Res: {w}x{h}",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (200, 200, 200),
            1,
            cv2.LINE_AA,
        )

        if extra_status:
            cv2.putText(
                annotated,
                extra_status,
                (20, h - 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 255),
                1,
                cv2.LINE_AA,
            )

        return annotated

    def stop(self) -> None:
        """Signal the capture loop to stop and wait for worker thread termination."""
        if not self._is_running:
            return

        logger.info("Stopping camera capture worker...")
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.0)
        self._is_running = False
        logger.info("Camera capture worker stopped.")

    def release(self) -> None:
        """Stop capture and release all camera hardware resources."""
        self.stop()
        with self._lock:
            if self._cap is not None:
                logger.info("Releasing camera hardware handle...")
                try:
                    self._cap.release()
                except Exception as e:
                    logger.error("Error releasing camera handle: %s", e)
                self._cap = None
            self._is_opened = False
            self._latest_frame = None
        logger.info("Camera hardware released successfully.")

    def __enter__(self):
        self.open()
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.release()

    def __del__(self):
        self.release()


def list_available_cameras(max_index: int = 4) -> List[int]:
    """Scan and return list of accessible video capture device indices."""
    available: List[int] = []
    for idx in range(max_index):
        try:
            cap = cv2.VideoCapture(idx)
            if cap.isOpened():
                ret, _ = cap.read()
                if ret:
                    available.append(idx)
                cap.release()
        except Exception:
            pass
    return available
