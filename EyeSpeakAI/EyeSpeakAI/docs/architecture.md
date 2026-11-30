# EyeSpeakAI – System Architecture

## 1. High-Level Architecture Overview

EyeSpeakAI is structured around a real-time reactive pipeline that ingests webcam video frames, processes facial and ocular geometry using Computer Vision, performs gaze and blink inference, and drives an assistive user interface with real-time caregiver synchronization.

```
+-------------------------------------------------------------------------+
|                              PATIENT END                                |
|                                                                         |
|  +------------------+         +--------------------+                    |
|  |  Standard Webcam | ------> | OpenCV / MediaPipe |                    |
|  +------------------+         | Face & Iris Mesh   |                    |
|                               +---------+----------+                    |
|                                         |                               |
|                                         v                               |
|                               +--------------------+                    |
|                               | Gaze & Blink Engine|                    |
|                               | - Eye Aspect Ratio |                    |
|                               | - Iris Center Ratio|                    |
|                               | - Smoothing Filter |                    |
|                               +---------+----------+                    |
|                                         |                               |
|                                         v                               |
|  +-------------------------------------------------+                    |
|  |             Patient Interface (React)           |                    |
|  |  - High-Contrast Grid Selection                 |                    |
|  |  - Dwell Engine (Progress Ring)                 |                    |
|  |  - Intentional Blink Confirmation               |                    |
|  |  - Text-to-Speech (TTS) Engine                  |                    |
|  +------------------------+------------------------+                    |
+---------------------------|---------------------------------------------+
                            | WebSocket (JSON Payloads)
                            v
+-------------------------------------------------------------------------+
|                             BACKEND SERVER                              |
|                                                                         |
|  +-------------------------------------------------+                    |
|  |            FastAPI ASGI Server (Python)         |                    |
|  |  - REST Endpoints (History, Profiles, Config)   |                    |
|  |  - WebSocket Telemetry & Broadcast Hub          |                    |
|  |  - SQLite Database (SQLAlchemy Engine)          |                    |
|  +------------------------+------------------------+                    |
+---------------------------|---------------------------------------------+
                            | WebSocket (Real-Time Sync)
                            v
+-------------------------------------------------------------------------+
|                           CAREGIVER END                                 |
|                                                                         |
|  +-------------------------------------------------+                    |
|  |         Caregiver Dashboard (React)             |                    |
|  |  - Real-time Message Stream                     |                    |
|  |  - Live Gaze Point & Dwell Telemetry            |                    |
|  |  - Emergency Alert Visual & Audio Notification  |                    |
|  |  - Acknowledgment Response Dispatch             |                    |
|  +-------------------------------------------------+                    |
+-------------------------------------------------------------------------+
```

---

## 2. Core Subsystems

### A. Computer Vision & Landmark Extraction
- **Face Landmarker**: Extracts 468+ 3D facial landmarks from standard RGB video frames.
- **Eye & Iris Contours**:
  - Right Eye & Left Eye boundary landmarks.
  - Iris center and peripheral landmarks (MediaPipe Iris landmarks).
- **Processing Rate Target**: 30 FPS at minimal CPU utilization.

### B. Gaze & Blink Detection Engine
- **Eye Aspect Ratio (EAR)**:
  $$\text{EAR} = \frac{||p_2 - p_6|| + ||p_3 - p_5||}{2 ||p_1 - p_4||}$$
  Detects eye closures. An intentional blink is differentiated from an involuntary reflexive blink by evaluating closure duration ($\Delta t \approx 250\text{ms} - 500\text{ms}$).
- **Horizontal & Vertical Iris Ratios**: Computes normalized relative position of the iris center between the medial and lateral canthi of the eye.
- **Stabilization & Jitter Reduction**: Exponential Moving Average (EMA) and 1€ filter applied to raw gaze coordinates to prevent jitter without introducing unacceptable latency.

### C. Selection Engine (Dwell Time + Blink Confirmation)
To prevent accidental triggering (Midas Touch problem):
1. **Target Highlight**: Hovering gaze on a cell starts the dwell countdown.
2. **Dwell Duration**: Configurable dwell threshold (e.g., $1000\text{ms} - 1500\text{ms}$).
3. **Intentional Blink Confirmation**: Configurable dual-mode selection (pure dwell or dwell + blink confirmation).

### D. Real-Time Telemetry & Synchronization
- FastAPI WebSocket hub broadcasts state events:
  - `gaze_focus`: Current hovered cell and normalized coordinates.
  - `message_sent`: Newly composed message to be spoken and displayed.
  - `emergency_alert`: High-priority distress signal.
  - `caregiver_ack`: Caregiver response ("On my way!").

### E. Persistence Layer
- SQLite database via SQLAlchemy:
  - `patients`: Patient profiles and calibration profiles.
  - `messages`: Historical records of sent messages, timestamps, and confidence ratings.
  - `alerts`: Log of emergency triggers and caregiver response latencies.
