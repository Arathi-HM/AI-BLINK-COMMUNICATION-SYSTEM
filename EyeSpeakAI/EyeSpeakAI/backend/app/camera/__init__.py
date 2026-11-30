"""Camera subsystem for real-time webcam capture and hardware management."""

from app.camera.config import CameraConfig, CameraDeviceInfo, FrameMetadata
from app.camera.exceptions import (
    CameraBusyError,
    CameraCaptureError,
    CameraError,
    CameraInitializationError,
    CameraNotFoundError,
    CameraPermissionError,
)
from app.camera.manager import CameraManager

__all__ = [
    "CameraConfig",
    "CameraDeviceInfo",
    "FrameMetadata",
    "CameraError",
    "CameraNotFoundError",
    "CameraPermissionError",
    "CameraBusyError",
    "CameraCaptureError",
    "CameraInitializationError",
    "CameraManager",
]
