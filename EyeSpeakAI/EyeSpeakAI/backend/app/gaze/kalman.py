"""Adaptive 2D Kalman Filter for gaze trajectory smoothing and jitter reduction."""

import math
from typing import Optional, Tuple
import numpy as np


class GazeKalmanFilter:
    """2D Constant-Velocity Adaptive Kalman Filter for eye gaze smoothing.

    State: [x, y, dx/dt, dy/dt]^T
    Measurement: [z_x, z_y]^T
    """

    def __init__(
        self,
        process_noise: float = 1e-3,
        measurement_noise: float = 1e-2,
        initial_x: float = 0.5,
        initial_y: float = 0.5,
    ):
        self.process_noise = process_noise
        self.base_measurement_noise = measurement_noise

        # State vector: [x, y, vx, vy]
        self.x = np.array([[initial_x], [initial_y], [0.0], [0.0]], dtype=np.float64)

        # State covariance P (4x4)
        self.P = np.diag([1e-2, 1e-2, 1e-1, 1e-1]).astype(np.float64)

        # Measurement matrix H (2x4)
        self.H = np.array(
            [[1.0, 0.0, 0.0, 0.0],
             [0.0, 1.0, 0.0, 0.0]],
            dtype=np.float64,
        )

        self._last_time: Optional[float] = None
        self._is_initialized = True

    def reset(self, x: float = 0.5, y: float = 0.5) -> None:
        """Reset state vector and covariance."""
        self.x = np.array([[x], [y], [0.0], [0.0]], dtype=np.float64)
        self.P = np.diag([1e-2, 1e-2, 1e-1, 1e-1]).astype(np.float64)
        self._last_time = None

    def update(
        self,
        meas_x: float,
        meas_y: float,
        dt: float = 0.033,
        confidence: float = 1.0,
    ) -> Tuple[float, float, float, float]:
        """Perform Predict and Update steps with adaptive measurement noise.

        Args:
            meas_x: Raw normalized gaze X measurement [0.0, 1.0].
            meas_y: Raw normalized gaze Y measurement [0.0, 1.0].
            dt: Time delta in seconds since previous update.
            confidence: Measurement confidence [0.0, 1.0].

        Returns:
            Tuple[float, float, float, float]: (smoothed_x, smoothed_y, vel_x, vel_y)
        """
        dt = max(1e-4, min(0.2, dt))

        # 1. State Transition Matrix F (4x4)
        F = np.array(
            [[1.0, 0.0, dt, 0.0],
             [0.0, 1.0, 0.0, dt],
             [0.0, 0.0, 1.0, 0.0],
             [0.0, 0.0, 0.0, 1.0]],
            dtype=np.float64,
        )

        # Process Noise Covariance Q (4x4)
        q = self.process_noise
        Q = np.array(
            [[(dt**4) / 4 * q, 0.0, (dt**3) / 2 * q, 0.0],
             [0.0, (dt**4) / 4 * q, 0.0, (dt**3) / 2 * q],
             [(dt**3) / 2 * q, 0.0, (dt**2) * q, 0.0],
             [0.0, (dt**3) / 2 * q, 0.0, (dt**2) * q]],
            dtype=np.float64,
        )

        # --- PREDICT STEP ---
        x_pred = F @ self.x
        P_pred = F @ self.P @ F.T + Q

        # --- ADAPTIVE MEASUREMENT NOISE R ---
        # When velocity is high (saccade), decrease R to follow rapid motion without lag.
        # When velocity is low (fixation), increase R to suppress micro-tremor jitter.
        vel_mag = math.hypot(x_pred[2, 0], x_pred[3, 0])
        speed_factor = max(0.2, 1.0 / (1.0 + 8.0 * vel_mag))
        conf_factor = 1.0 / max(0.1, confidence)

        r_val = self.base_measurement_noise * speed_factor * conf_factor
        R = np.diag([r_val, r_val]).astype(np.float64)

        # --- UPDATE STEP ---
        z = np.array([[meas_x], [meas_y]], dtype=np.float64)
        y_residual = z - (self.H @ x_pred)
        S = self.H @ P_pred @ self.H.T + R
        K = P_pred @ self.H.T @ np.linalg.inv(S)  # Kalman Gain

        self.x = x_pred + K @ y_residual
        I = np.eye(4, dtype=np.float64)
        self.P = (I - K @ self.H) @ P_pred

        # Clamp position coordinates safely within [0.0, 1.0]
        smooth_x = float(np.clip(self.x[0, 0], 0.0, 1.0))
        smooth_y = float(np.clip(self.x[1, 0], 0.0, 1.0))
        vx = float(self.x[2, 0])
        vy = float(self.x[3, 0])

        self.x[0, 0] = smooth_x
        self.x[1, 0] = smooth_y

        return smooth_x, smooth_y, vx, vy
