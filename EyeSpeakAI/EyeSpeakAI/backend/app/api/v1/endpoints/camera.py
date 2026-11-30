"""FastAPI REST Endpoints for Camera Acquisition Hardware Status & Scanning."""

from typing import Any, Dict, List
from fastapi import APIRouter

from app.camera.manager import CameraManager, list_available_cameras
from app.core.config import settings

router = APIRouter()


@router.get("/status", response_model=Dict[str, Any], summary="Get Camera Hardware Status")
def get_camera_status():
    """Retrieve operational status of the primary video capture hardware."""
    available_devices = list_available_cameras(max_index=4)
    has_camera = len(available_devices) > 0

    return {
        "status": "online" if has_camera else "simulated_hardware_fallback",
        "has_physical_camera": has_camera,
        "default_device_index": settings.DEFAULT_CAMERA_INDEX,
        "available_camera_indices": available_devices,
        "resolution": "1280x720",
        "target_fps": 30,
        "mode": "Live Acquisition" if has_camera else "Accessible Mouse/Touch Simulation Fallback",
    }


@router.get("/devices", response_model=List[int], summary="Enumerate System Cameras")
def get_available_cameras():
    """Enumerate accessible camera indices on local machine."""
    return list_available_cameras(max_index=4)
