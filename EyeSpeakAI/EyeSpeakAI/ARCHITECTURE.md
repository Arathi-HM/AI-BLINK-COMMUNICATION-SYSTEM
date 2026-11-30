# EyeSpeakAI – Comprehensive Architecture Documentation

> **Scope Notice:** This document details the technical software architecture of EyeSpeakAI, an assistive communication prototype for locked-in patients.

---

## 🏛️ High-Level System Diagram

```
+-----------------------------------------------------------------------------------+
|                                 WEBCAM INPUT                                      |
+-----------------------------------------------------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|               VISION PIPELINE (MediaPipe Tasks FaceLandmarker)                    |
| - Primary Face Extraction   - Eye Bounding Boxes   - Iris Landmarks (468/473)     |
+-----------------------------------------------------------------------------------+
                      |                                       |
                      v                                       v
+------------------------------------+   +------------------------------------------+
|  GAZE ESTIMATOR SUBSYSTEM          |   |  INTENTIONAL BLINK DETECTOR              |
|  - Feature Extractor               |   |  - Eye Aspect Ratio (EAR) Math           |
|  - Polynomial Gaze Mapper          |   |  - Temporal EMA Noise Smoothing          |
|  - 2D Adaptive Kalman Filter       |   |  - Duration & Symmetry Classification    |
|  - Fixation Stability Classifier   |   |  - Debounce Cooldown Filter              |
+------------------------------------+   +------------------------------------------+
                      \                                       /
                       v                                     v
+-----------------------------------------------------------------------------------+
|                   SELECTION STATE MACHINE & COORDINATOR                           |
|  IDLE  <-->  GAZING  <-->  DWELLING  <-->  READY  -->  BLINK_CONFIRM  --> SELECTED |
|  * Strict Safety Rule: Gaze Dwell primes READY; Voluntary Blink commits SELECTION |
+-----------------------------------------------------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|                   MESSAGE COMPOSITION & AI PREDICTION ENGINE                      |
|  - Stateful MessageBuilder         - Sub-2ms Deterministic Predictor              |
|  - Template Expander Rules         - Virtual Keyboard Generator                   |
+-----------------------------------------------------------------------------------+
               /                          |                          \
              v                           v                           v
+------------------------+  +---------------------------+  +------------------------+
| TEXT-TO-SPEECH (TTS)   |  | WEBSOCKET TELEMETRY HUB   |  | SQLITE + SQLALCHEMY DB |
| - SpeechQueueManager   |  | - Caregiver Broadcast     |  | - 10 Relational Models |
| - Native Pyttsx3 Engine|  | - Emergency Strobe Alert  |  | - Repository Layer     |
+------------------------+  +---------------------------+  +------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|                   CAREGIVER MONITORING & ANALYTICS DASHBOARD                      |
|  - Real-Time Message Feed          - Emergency Strobe & Ack Button                |
|  - System Performance Metrics      - Interaction Frequency Charts                 |
+-----------------------------------------------------------------------------------+
```

---

## 🧩 Detailed Subsystem Architecture

### 1. Webcam Ingestion Subsystem (`backend/app/camera/`)
- **`CameraManager`**: Background threaded frame acquisition engine preventing main loop blocking.
- **Hardware Enumeration**: Scans available video capture indices (`0..3`).
- **Rolling FPS Counter**: Computes moving average frame rates.

### 2. MediaPipe Vision Pipeline (`backend/app/vision/`)
- **`Detector`**: Integrates MediaPipe Tasks `FaceLandmarker`.
- **`EyeExtractor`**: Computes pixel bounding boxes and extracts left/right iris centers.

### 3. Intentional Blink Detection Engine (`backend/app/blink/`)
- **`EAR` Math**: Calculates geometric eye aspect ratios in 2D pixel space.
- **Hysteresis State Machine**: Classifies involuntary blinks (~80-220ms), intentional blinks (~220-850ms), and prolonged eye closures (>850ms).
- **Debounce Cooldown**: 350ms refractory period suppressing duplicate triggers.

### 4. Gaze Estimation & 9-Point Calibration (`backend/app/gaze/`)
- **`PolynomialGazeMapper`**: Maps scale-invariant iris/head features to screen coordinates.
- **2D Kalman Filter**: Constant-velocity state space model removing micro-fixation jitter.

### 5. Selection State Machine (`backend/app/board/state_machine.py`)
- **7-State Lifecycle**: `IDLE`, `GAZING`, `DWELLING`, `READY`, `BLINK_CONFIRMATION`, `SELECTED`, `ERROR`.
- **Gaze + Blink Safety Guard**: Gaze dwell primes item into `READY`, but ONLY an intentional blink commits selection.

### 6. Message Builder & AI Prediction (`backend/app/message/` & `backend/app/prediction/`)
- **`MessageBuilder`**: Real-time token composition with undo stack.
- **`PredictionService`**: Sub-2ms offline deterministic suggestions fallback.

### 7. WebSocket Telemetry & Caregiver Station (`backend/app/websocket/` & `frontend/caregiver.html`)
- **`ConnectionManager`**: Multi-client WebSocket broker broadcasting selections and emergency alerts to caregivers.

### 8. Text-to-Speech Subsystem (`backend/app/tts/`)
- **`SpeechQueueManager`**: Priority speech queue with duplicate phrase suppression (2.0s refractory window) and caregiver replay.

### 9. Emergency Communication Mechanism (`backend/app/emergency/`)
- **`EmergencyManager`**: Handles explicit patient emergency selections, acoustic alarm chimes, and caregiver response acknowledgement.

### 10. Relational Database Layer (`backend/app/db/` & `backend/app/models/`)
- **10 SQLAlchemy ORM Models**: `Patient`, `Caregiver`, `PatientPreference`, `Calibration`, `Session`, `BlinkEvent`, `GazeEvent`, `CommunicationMessage`, `EmergencyEvent`, `Analytics`.

### 11. System Performance Analytics (`backend/app/analytics/`)
- **Metrics Aggregation**: Calculates 11 interaction efficiency metrics labeled with non-medical performance disclaimers.
