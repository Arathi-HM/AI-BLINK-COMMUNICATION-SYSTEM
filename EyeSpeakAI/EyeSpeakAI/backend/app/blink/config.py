"""Configuration parameters for the Intentional Blink Detection Engine."""

from dataclasses import dataclass


@dataclass
class BlinkConfig:
    """Configurable thresholds and temporal timing for blink detection."""

    # Eye Aspect Ratio (EAR) Thresholds with Hysteresis
    ear_closed_threshold: float = 0.20     # EAR below this is considered CLOSED
    ear_open_threshold: float = 0.25       # EAR above this is considered OPEN (hysteresis)

    # Duration Windows (Milliseconds)
    min_involuntary_duration_ms: float = 70.0    # Sub-70ms is sensor noise / glitch
    min_intentional_duration_ms: float = 220.0   # 220ms+ is voluntary / intentional
    max_intentional_duration_ms: float = 850.0   # Beyond 850ms is prolonged closure / rest
    ideal_intentional_duration_ms: float = 380.0 # Center target for 1.0 confidence

    # Debounce and Temporal Filtering
    debounce_time_ms: float = 350.0              # Post-blink refractory cooldown period
    smoothing_alpha: float = 0.65                # Exponential Moving Average weight (0 < alpha <= 1.0)
    asymmetry_tolerance: float = 0.30            # Max allowed difference between left and right EAR

    # Visual Feedback Pulse
    confirmation_pulse_duration_ms: float = 400.0  # Duration to hold "BLINK: YES" on screen
