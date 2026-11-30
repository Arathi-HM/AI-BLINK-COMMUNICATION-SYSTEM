"""Camera configuration and device info models."""

from typing import Optional, List, Tuple
from dataclasses import dataclass, field


@dataclass
class CameraConfig:
    """Configuration settings for camera capture."""

    camera_index: int = 0
    width: int = 1280
    height: int = 720
    target_fps: int = 30
    buffer_size: int = 1
    backend: Optional[int] = None  # None = auto (cv2.CAP_ANY / cv2.CAP_DSHOW on Windows)
    auto_reconnect: bool = True
    max_reconnect_attempts: int = 3


@dataclass
class CameraDeviceInfo:
    """Information about a detected camera hardware device."""

    index: int
    name: str
    is_available: bool
    backend_name: str
    default_resolution: Optional[Tuple[int, int]] = None


@dataclass
class FrameMetadata:
    """Metadata associated with a captured video frame."""

    timestamp: float
    frame_number: int
    fps: float
    width: int
    height: int
    is_valid: bool
