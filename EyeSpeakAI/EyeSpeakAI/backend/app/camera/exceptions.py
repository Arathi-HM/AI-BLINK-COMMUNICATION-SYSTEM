"""Custom exceptions for the camera subsystem."""


class CameraError(Exception):
    """Base exception for all camera related errors."""

    def __init__(self, message: str, camera_index: int = -1):
        super().__init__(message)
        self.camera_index = camera_index


class CameraNotFoundError(CameraError):
    """Raised when the specified camera index or device cannot be found."""

    pass


class CameraPermissionError(CameraError):
    """Raised when access to the camera is denied by the operating system or security settings."""

    pass


class CameraBusyError(CameraError):
    """Raised when the camera is currently locked or in use by another application."""

    pass


class CameraCaptureError(CameraError):
    """Raised when capturing frames from the camera device fails repeatedly."""

    pass


class CameraInitializationError(CameraError):
    """Raised when camera initialization or property configuration fails."""

    pass
