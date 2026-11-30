"""Unit tests for the Camera subsystem and CameraManager."""

import time
import pytest
import numpy as np

from app.camera.config import CameraConfig, CameraDeviceInfo, FrameMetadata
from app.camera.exceptions import (
    CameraBusyError,
    CameraCaptureError,
    CameraError,
    CameraNotFoundError,
    CameraPermissionError,
)
from app.camera.manager import CameraManager


def test_camera_config_defaults():
    """Verify default values in CameraConfig."""
    config = CameraConfig()
    assert config.camera_index == 0
    assert config.width == 1280
    assert config.height == 720
    assert config.target_fps == 30
    assert config.buffer_size == 1


def test_camera_config_custom():
    """Verify custom settings in CameraConfig."""
    config = CameraConfig(camera_index=2, width=640, height=480, target_fps=60)
    assert config.camera_index == 2
    assert config.width == 640
    assert config.height == 480
    assert config.target_fps == 60


def test_camera_manager_invalid_device():
    """Verify that opening a non-existent device index raises CameraNotFoundError."""
    # Index 99 is virtually guaranteed not to exist on any machine
    config = CameraConfig(camera_index=99)
    manager = CameraManager(config=config)

    with pytest.raises(CameraNotFoundError) as exc_info:
        manager.open()

    assert exc_info.value.camera_index == 99
    assert "could not be opened" in str(exc_info.value)
    assert not manager.is_opened()
    assert not manager.is_running()


def test_camera_manager_read_unopened():
    """Verify that reading from an unopened CameraManager returns is_valid=False without crashing."""
    manager = CameraManager()
    success, frame, metadata = manager.read_frame()

    assert success is False
    assert frame is None
    assert metadata.is_valid is False
    assert metadata.fps == 0.0


def test_camera_telemetry_overlay():
    """Verify telemetry HUD overlay draws correctly onto a synthetic frame."""
    manager = CameraManager()
    synthetic_frame = np.zeros((720, 1280, 3), dtype=np.uint8)

    annotated = manager.draw_telemetry_overlay(synthetic_frame, fps=29.8, extra_status="Testing")

    assert annotated is not None
    assert annotated.shape == (720, 1280, 3)
    # The overlay modifies pixels, so annotated should not be entirely black
    assert np.any(annotated > 0)


def test_list_available_cameras_does_not_crash():
    """Verify that scanning for cameras executes cleanly and returns a list."""
    devices = CameraManager.list_available_cameras(max_to_probe=2)
    assert isinstance(devices, list)
    for dev in devices:
        assert isinstance(dev, CameraDeviceInfo)
        assert dev.index >= 0
