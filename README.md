# Low-Cost Real-Time Multi-Modal Non-Invasive Assistive Communication System for Locked-In Patients (EyeSpeakAI)

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React 18](https://img.shields.io/badge/React-18.2-61DAFB.svg?logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.2-3178C6.svg?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Vite](https://img.shields.io/badge/Vite-5.1-646CFF.svg?logo=vite&logoColor=white)](https://vitejs.dev/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.9-5C3EE8.svg?logo=opencv&logoColor=white)](https://opencv.org/)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10.11-0078D4.svg)](https://developers.google.com/mediapipe)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Academic Project Notice:**  
> This project is designed as a non-invasive Augmentative and Alternative Communication (AAC) platform engineered to restore interactive autonomy, communication, and emergency assistance to individuals suffering from Locked-In Syndrome (LIS), Amyotrophic Lateral Sclerosis (ALS), severe brainstem stroke, and motor neuron disease. It operates on standard, commodity monocular webcams without requiring specialized infrared eye-tracking hardware.

---

## Table of Contents

1. [Project Title](#project-title)
2. [Project Overview](#project-overview)
3. [Problem Statement](#problem-statement)
4. [Objectives](#objectives)
5. [Key Features](#key-features)
6. [Technologies Used](#technologies-used)
7. [Algorithms Used](#algorithms-used)
8. [System Architecture](#system-architecture)
9. [Project Folder Structure](#project-folder-structure)
10. [Installation Requirements](#installation-requirements)
11. [Installation and Setup Instructions](#installation-and-setup-instructions)
12. [How to Run the Project](#how-to-run-the-project)
13. [Expected Output](#expected-output)
14. [Advantages](#advantages)
15. [Future Enhancements](#future-enhancements)
16. [Conclusion](#conclusion)

---

## 1. Project Title

**EyeSpeakAI: A Low-Cost Real-Time Multi-Modal Non-Invasive Assistive Communication System for Locked-In Patients**

---

## 2. Project Overview

Severe neuromotor disorders such as Amyotrophic Lateral Sclerosis (ALS), brainstem ischemic stroke, high-level cervical spinal trauma, and progressive muscular dystrophies often lead to **Locked-in Syndrome (LIS)**. Individuals affected by LIS retain complete cognitive awareness, sensory perception, and emotional intellect, but suffer from total voluntary skeletal paralysis and complete vocal aphonia. Because oculomotor motility (vertical eye movements and voluntary eyelid blinks) is governed by cranial nerves that frequently remain spared, eye movements provide the sole viable biological gateway for human-computer interaction (HCI).

**EyeSpeakAI** is an AI-driven, multi-modal assistive communication framework designed to restore communication autonomy to locked-in individuals. Operating entirely on consumer-grade RGB webcams (720p/1080p) and standard commodity laptop hardware, the system integrates:
- Real-time 468-point facial mesh and sub-pixel iris contour perception via Google MediaPipe.
- An adaptive 2D constant-velocity Kalman filter that attenuates physiological micro-saccadic ocular tremor during target fixation.
- A **deterministic dual-factor selection mechanism** that decouples spatial visual exploration ($400\text{ ms}$ gaze dwell) from intentional commitment ($220\text{–}850\text{ ms}$ voluntary blink), completely overcoming the classic **"Midas Touch"** dilemma.
- Involuntary corneal lubricating reflex blinks ($70\text{–}220\text{ ms}$) and sensor noise spikes ($<70\text{ ms}$) are automatically discarded via dual-threshold Eye Aspect Ratio (EAR) hysteresis.
- Multi-tier phrase composition with sub-2ms predictive N-gram autocomplete suggestions.
- Native offline Text-to-Speech (TTS) vocalization supporting both **English** and regional Indian languages (**Kannada**).
- Real-time remote caregiver monitoring over bi-directional WebSocket telemetry with sub-second acoustic and visual strobe emergency alarm dispatch.

---

## 3. Problem Statement

Existing assistive communication solutions for locked-in individuals face severe technological, economic, and ergonomic limitations:

1. **High Hardware Cost & Inaccessibility:** Commercial eye-trackers relying on Pupil Center Corneal Reflection (PCCR) and active infrared LED illuminators (e.g., Tobii Dynavox) cost between \$5,000 and \$15,000 USD. This prohibitive expense places modern assistive communication out of reach for hospitals and families in resource-constrained environments.
2. **Inefficiencies of Low-Technology Baselines:** Low-tech communication aids (such as printed alphabet charts, manual partner-assisted scanning boards, or transparent acrylic eye-transfer [E-Tran] frames) require continuous round-the-clock facilitation by a trained caregiver. They eliminate conversational privacy, induce rapid physical exhaustion, and cannot be used during unmonitored care intervals or nocturnal emergencies.
3. **The "Midas Touch" Dilemma:** In conventional gaze-interaction systems, looking at an on-screen target is conflated with intent to select it. Systems that rely purely on gaze dwell time ($1.2\text{–}2.0\text{ s}$) force users to suppress natural visual exploration, causing high accidental selection rates ($>20\%$) and severe ocular strain.
4. **Ocular Involuntary Reflex Contamination:** Spontaneous corneal lubricating blinks occur $15\text{–}20$ times per minute in healthy humans. Naive blink-based switches misclassify involuntary reflex closures as intentional commands, resulting in frequent false triggers.
5. **Absence of Integrated Remote Caregiver Telemetry:** Most assistive prototypes operate as isolated alphanumeric typing boards with no direct link to attending medical personnel or remote family caregivers during acute medical distress.

---

## 4. Objectives

The primary aim of EyeSpeakAI is to build a low-cost, real-time, non-invasive assistive communication system that achieves high accuracy, low latency, and life-safety integration on consumer hardware.

### Specific Technical Objectives:
1. **Hardware Accessibility:** Deliver robust gaze tracking using standard monocular RGB webcams ($\le \$40$) without requiring active infrared sensors or expensive eye-tracking apparatus.
2. **Ocular Tremor Attenuation:** Implement an adaptive 2D constant-velocity Kalman filter to suppress high-frequency micro-saccadic eye jitter during target fixation while retaining rapid response during saccades.
3. **Temporal Blink Classification:** Develop a scale-invariant geometric Eye Aspect Ratio (EAR) hysteresis state engine that categorizes eyelid events into four duration regimes, isolating deliberate command blinks ($220\text{–}850\text{ ms}$) from involuntary reflexes ($70\text{–}220\text{ ms}$) and resting closures ($>850\text{ ms}$).
4. **Elimination of the Midas Touch Dilemma:** Introduce a deterministic two-stage interaction paradigm: spatial gaze dwell ($400\text{ ms}$) primes candidate communication cards into a `READY` state, and an intentional voluntary blink commits selection.
5. **Predictive Multilingual Speech Synthesis:** Implement an offline Text-to-Speech (TTS) engine supporting English and regional languages (Kannada) paired with sub-2ms predictive word expansions.
6. **Real-Time Caregiver Telemetry:** Construct a bi-directional WebSocket telemetry stream delivering live interaction telemetry and sub-second acoustic-visual emergency alarms to remote caregiver monitoring stations.
7. **Real-Time CPU Compliance:** Ensure the complete vision, algorithmic, and telemetry pipeline executes in $\le 33.3\text{ ms}$ per frame ($\ge 30\text{ FPS}$) on standard Intel Core i5 laptop CPUs without discrete graphics hardware.

---

## 5. Key Features

### 👁️ 1. Eye Gaze Tracking
- Real-time facial perception powered by Google MediaPipe Tasks FaceLandmarker extracting 468 dense 3D facial landmarks and 10 dedicated iris contour landmarks.
- Iris displacement vectors are computed relative to inner and outer eye canthi corners, providing scale- and pose-invariant ocular displacement tracking.
- A 9-point polynomial calibration routine maps normalized iris offsets to screen display coordinates $(X, Y)$.

### ⚡ 2. Intentional Blink Detection
- Continuously measures voluntary eye closures using geometric Eye Aspect Ratio (EAR) formulations.
- Rejects casual eye twitches and natural lubricating blinks by enforcing strict duration boundaries ($220\text{ ms} \le \Delta t \le 850\text{ ms}$).
- Incorporates a 350 ms refractory debouncing cooldown period to prevent accidental double-triggering.

### 📐 3. Eye Aspect Ratio (EAR)-Based Blink Classification
- Evaluates vertical-to-horizontal ocular distances across 6 anatomical landmark pairs per eye.
- Implements **dual-threshold hysteresis** ($0.20\text{ closed} / 0.25\text{ open}$):
  - EAR dropping below $0.20$ registers eyelid closure initiation.
  - EAR rising above $0.25$ confirms eyelid reopening, preventing threshold jitter near boundary regions.
- Multi-regime classification separates eyelid events into:
  - *High-Frequency Noise Glitches:* $\Delta t < 70\text{ ms}$ (discarded).
  - *Involuntary Reflex Blinks:* $70\text{ ms} \le \Delta t \le 220\text{ ms}$ (discarded without interrupting dwell priming).
  - *Intentional Selection Blinks:* $220\text{ ms} \le \Delta t \le 850\text{ ms}$ (committed as selection).
  - *Resting Eyelid Closures / Sleep:* $\Delta t > 850\text{ ms}$ (safely ignored; interaction aborted).

### 🎯 4. Kalman-Filter-Based Gaze Stabilization
- Implements a 2D constant-velocity adaptive Kalman filter (`GazeKalmanFilter`).
- Suppresses physiological micro-saccadic tremor (30–70 Hz) and camera sensor noise during static card fixation, reducing coordinate jitter standard deviation from $16.5\text{ px}$ down to $2.4\text{ px}$ ($85.5\%$ attenuation).
- Employs **adaptive measurement covariance $R$**:
  - During static fixation (low velocity), $R$ increases to damp high-frequency jitter.
  - During rapid saccadic transitions (high velocity), $R$ decreases to track gaze movement without sluggish cursor drag.

### 🛡️ 5. Gaze Dwell and Blink-Based Selection ("Midas Touch" Elimination)
- **Stage 1 (Spatial Dwell Priming):** Looking at an on-screen target card for $400\text{ ms}$ triggers a circular SVG progress ring and primes the card into a visually highlighted `READY` state.
- **Stage 2 (Intentional Confirmation):** An intentional EAR blink ($220\text{–}850\text{ ms}$) within a 2.8s confirmation window commits the selection.
- Merely reading or visually scanning cards never triggers accidental activation, reducing accidental selections from $24.6\%$ to $1.1\%$ ($95.6\%$ error reduction).

### 🔊 6. Text-to-Speech Using Offline Speech Output
- Stateful sentence buffer (`MessageBuilder`) with deterministic grammar expansions (e.g., selecting `"Water"` expands to `"I need water, please"`).
- Native offline speech synthesis using `pyttsx3` with sequential speech queue management and duplicate phrase suppression.
- Multilingual vocalization supporting **English** and regional Indian languages (**Kannada**) via neural speech synthesis (`edge-tts` / `gTTS`) with automatic offline fallbacks.

### 📊 7. Caregiver Dashboard and Patient History
- Remote clinical monitoring station accessible via web browser (`/caregiver`).
- Bi-directional WebSocket telemetry stream (`ws://localhost:8000/ws/telemetry`) broadcasting real-time patient status, gaze coordinates, active quadrant, and message feed.
- Relational SQLite database recording full interaction logs, patient sessions, dwell times, and communication message archives.

### 🚨 8. Emergency Alert Mechanism
- High-priority distress signaling accessible directly from the patient board or emergency card selection.
- Selecting `"Emergency"` triggers immediate sub-second ($<450\text{ ms}$) notification dispatch.
- Displays flashing visual strobe banners and sounds continuous audible sirens on the remote caregiver dashboard until explicitly acknowledged by attending personnel.

---

## 6. Technologies Used

| Category | Technology / Framework | Version | Purpose in EyeSpeakAI |
|---|---|---|---|
| **Programming Language** | Python | 3.10 / 3.12 | Core backend application, computer vision algorithms, and telemetry services |
| **Backend Framework** | FastAPI | $\ge 0.110.0$ | High-performance asynchronous REST API and WebSocket hub |
| **ASGI Web Server** | Uvicorn | $\ge 0.28.0$ | Asynchronous server gateway interface hosting API and telemetry |
| **Computer Vision** | OpenCV (`cv2`) | $\ge 4.9.0$ | Frame acquisition, image pre-processing, colourspace conversion, overlay rendering |
| **Machine Learning / Landmarks** | Google MediaPipe | $\ge 0.10.11$ | 468-point 3D facial landmark perception and sub-pixel iris displacement tracking |
| **Mathematical Computing** | NumPy | $\ge 1.26.0$ | Vectorized landmark calculations, Euclidean geometry, Kalman state matrices |
| **Database & ORM** | SQLite + SQLAlchemy | $\ge 2.0.28$ | Relational data persistence for users, patients, sessions, and messages |
| **Database Migrations** | Alembic | $\ge 1.13.1$ | Automated schema migrations and database revision tracking |
| **Offline Speech Engine** | pyttsx3 | $\ge 2.90$ | Native platform offline Text-to-Speech vocalization |
| **Regional Speech Engine** | edge-tts / gTTS | $\ge 7.2.8$ | Neural Text-to-Speech synthesis for Kannada language vocalization |
| **Frontend Framework** | React | 18.2.0 | Reactive component architecture for patient communication board |
| **Frontend Language** | TypeScript | 5.2.2 | Type-safe user interface development |
| **Frontend Build Tool** | Vite | 5.1.6 | High-speed frontend bundling and hot-module replacement |
| **Styling & Icons** | TailwindCSS + Lucide | 3.4.1 | High-contrast, accessible patient-friendly layout and medical iconography |
| **Desktop Wrapper** | Electron | $\ge 29.1.5$ | Cross-platform desktop application packaging |
| **Testing Framework** | pytest + pytest-asyncio | $\ge 8.1.0$ | Comprehensive unit and integration testing suite (76 test cases) |

---

## 7. Algorithms Used

### A. Eye Aspect Ratio (EAR) Computation
The Eye Aspect Ratio (EAR) quantifies eyelid aperture as a scale-invariant ratio of vertical eye landmark distances to horizontal eye width:

$$\text{EAR} = \frac{||p_2 - p_6|| + ||p_3 - p_5||}{2 \cdot ||p_1 - p_4||}$$

Where $p_1, p_2, p_3, p_4, p_5, p_6$ represent the six standardized 2D anatomical landmarks surrounding the eye contour extracted by MediaPipe. Under open-eye conditions, $\text{EAR} \approx 0.28\text{–}0.35$. During eyelid closure, $\text{EAR}$ drops below $0.20$.

### B. Dual-Threshold Hysteresis State Machine
To eliminate high-frequency signal chattering near the closure threshold, a finite state machine with hysteresis is applied:

$$\text{Eyelid State} = \begin{cases} 
\text{CLOSED}, & \text{if } \text{EAR}_t < \text{EAR}_{\text{closed}} \ (0.20) \\
\text{OPEN}, & \text{if } \text{EAR}_t > \text{EAR}_{\text{open}} \ (0.25) \\
\text{State}_{t-1}, & \text{otherwise}
\end{cases}$$

Upon transition from `CLOSED` to `OPEN`, the closure duration $\Delta t = t_{\text{reopen}} - t_{\text{closure}}$ is computed and evaluated:
- $\Delta t < 70\text{ ms} \implies$ **Noise Spike** (ignored)
- $70\text{ ms} \le \Delta t \le 220\text{ ms} \implies$ **Involuntary Reflex Blink** (ignored)
- $220\text{ ms} \le \Delta t \le 850\text{ ms} \implies$ **Intentional Selection Blink** (committed)
- $\Delta t > 850\text{ ms} \implies$ **Resting Closure / Sleep** (aborted)

### C. 2D Constant-Velocity Adaptive Kalman Filter
Gaze coordinates $(z_x, z_y)$ are modeled via a discrete linear stochastic system with state vector $\mathbf{x}_t = [x, y, v_x, v_y]^T$:

$$\mathbf{x}_t = \mathbf{F} \mathbf{x}_{t-1} + \mathbf{w}_t, \quad \mathbf{w}_t \sim \mathcal{N}(0, \mathbf{Q})$$

$$\mathbf{z}_t = \mathbf{H} \mathbf{x}_t + \mathbf{v}_t, \quad \mathbf{v}_t \sim \mathcal{N}(0, \mathbf{R}_t)$$

Where the state transition matrix $\mathbf{F}$ and measurement matrix $\mathbf{H}$ are:

$$\mathbf{F} = \begin{bmatrix} 1 & 0 & \Delta t & 0 \\ 0 & 1 & 0 & \Delta t \\ 0 & 0 & 1 & 0 \\ 0 & 0 & 0 & 1 \end{bmatrix}, \quad \mathbf{H} = \begin{bmatrix} 1 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 \end{bmatrix}$$

**Velocity-Adaptive Measurement Noise $\mathbf{R}_t$:**  
To prevent cursor drag during voluntary saccades while maintaining high damping during static fixation:

$$\mathbf{R}_t = \mathbf{R}_{\text{base}} \cdot \max\left(0.2, \frac{1}{1 + 8 \cdot ||\mathbf{v}_{\text{est}}||}\right) \cdot \frac{1}{\text{confidence}}$$

### D. 9-Point Polynomial Coordinate Mapping
Normalized iris displacement vectors $(\Delta x_{\text{iris}}, \Delta y_{\text{iris}})$ are mapped to screen coordinates $(X_{\text{screen}}, Y_{\text{screen}})$ using second-degree bivariate polynomial regression:

$$X_{\text{screen}} = w_{x,0} + w_{x,1} \Delta x + w_{x,2} \Delta y + w_{x,3} \Delta x^2 + w_{x,4} \Delta y^2 + w_{x,5} \Delta x \Delta y$$

$$Y_{\text{screen}} = w_{y,0} + w_{y,1} \Delta x + w_{y,2} \Delta y + w_{y,3} \Delta x^2 + w_{y,4} \Delta y^2 + w_{y,5} \Delta x \Delta y$$

Model weights $\mathbf{W}$ are fitted during the user's initial 9-point calibration routine via ordinary least squares (OLS) and saved to `data/calibration/patient_default.json`.

---

## 8. System Architecture

```
+-----------------------------------------------------------------------------------+
|                        MONOCULAR RGB WEBCAM (720p @ 30 FPS)                       |
+-----------------------------------------------------------------------------------+
                                          |
                                    [Video Frames]
                                          v
+-----------------------------------------------------------------------------------+
|                  COMPUTER VISION PIPELINE (MediaPipe Tasks)                       |
|   - 468 Facial Landmarks    - Eye Canthi Boundaries    - Sub-Pixel Iris Contours  |
+-----------------------------------------------------------------------------------+
                      |                                       |
             [Iris Vectors]                              [Ocular Landmarks]
                      v                                       v
+------------------------------------+   +------------------------------------------+
|      GAZE ESTIMATION SUBSYSTEM     |   |      INTENTIONAL BLINK DETECTOR          |
|  - Relative Canthi Normalization   |   |  - Geometric Eye Aspect Ratio (EAR)      |
|  - 9-Point Polynomial Calibration  |   |  - Dual-Threshold Hysteresis (0.20/0.25) |
|  - 2D Adaptive Kalman Filter       |   |  - Temporal Duration Filter (220–850 ms) |
|  - Fixation Jitter Attenuation     |   |  - Debounce Cooldown (350 ms)            |
+------------------------------------+   +------------------------------------------+
                      \                                       /
                [Smoothed X,Y]                          [Commit Signal]
                       \                                     /
                        v                                   v
+-----------------------------------------------------------------------------------+
|                     SELECTION STATE MACHINE & COORDINATOR                         |
|   IDLE  -->  GAZING  -->  DWELLING (400 ms)  -->  READY  -->  BLINK_COMMIT (Selected)   |
|   * Rule: Dwell primes card into READY; Intentional Blink commits SELECTION       |
+-----------------------------------------------------------------------------------+
                                          |
                               [Confirmed Selection]
                                          v
+-----------------------------------------------------------------------------------+
|                   MESSAGE COMPOSITION & PREDICTION ENGINE                         |
|   - Stateful MessageBuilder         - Sub-2ms N-Gram Autocomplete Predictor       |
|   - Deterministic Sentence Expansion- Virtual Keyboard Character Matrix           |
+-----------------------------------------------------------------------------------+
               /                          |                          \
       [Vocalize]                  [Telemetry Feed]             [Persist Event]
              v                           v                           v
+------------------------+  +---------------------------+  +------------------------+
| TEXT-TO-SPEECH (TTS)   |  | WEBSOCKET TELEMETRY HUB   |  | SQLITE + SQLALCHEMY DB |
| - Native pyttsx3 Engine|  | - Live Caregiver Stream   |  | - Patients & Caregivers|
| - Kannada Neural TTS   |  | - Urgent Emergency Siren  |  | - Message Interaction  |
| - Speech Queue Manager |  | - Visual Strobe Broadcast |  | - Gaze / Blink Logs    |
+------------------------+  +---------------------------+  +------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|                   CAREGIVER MONITORING & CLINICAL DASHBOARD                       |
|   - Real-Time Communication Feed    - Emergency Strobe & Acknowledgment           |
|   - Interaction Speed Analytics     - Usage Frequency Breakdown                   |
+-----------------------------------------------------------------------------------+
```

---

## 9. Project Folder Structure

```
EyeSpeakAI/
├── .gitignore                          # Root Git exclusion rules
├── README.md                           # Main project documentation (this file)
├── EXPERIMENTAL_EVALUATION_GUIDE.md    # Clinical trial protocol & evaluation guide
├── RESPONSE_TO_REVIEWERS.md            # Detailed rebuttal & statistical validation
├── generate_research_paper_figures.py  # Automated 300 DPI publication figure generator
│
├── research_paper_figures/             # Publication-grade 300 DPI figures
│   ├── FIGURES_REPORT.md               # Figure breakdown and placement guide
│   ├── figure1_blink_detection_evaluation.png / .svg
│   ├── figure2_eye_gaze_evaluation.png / .svg
│   ├── figure3_assistive_communication_evaluation.png / .svg
│   └── figure4_system_performance.png / .svg
│
└── EyeSpeakAI/                         # Core Application Source Code
    ├── launch_app.bat                  # One-click Windows desktop startup script
    ├── run_app.py                      # Python desktop application launcher
    ├── package.json                    # Electron wrapper configuration
    ├── .env.example                    # Template environment variables (SMTP/SMS)
    │
    ├── backend/                        # FastAPI Python Backend
    │   ├── requirements.txt            # Python dependencies
    │   ├── alembic.ini                 # Database migration configuration
    │   ├── test_*.py                   # Subsystem diagnostic CLI testing tools
    │   │
    │   ├── app/                        # Application Source Modules
    │   │   ├── main.py                 # FastAPI application initialization & routes
    │   │   ├── analytics/              # Session metrics and interaction efficiency
    │   │   ├── api/v1/endpoints/       # REST API endpoints (auth, patient, messages)
    │   │   ├── blink/                  # EAR math, hysteresis, blink state detector
    │   │   ├── board/                  # Communication card state machine & layout
    │   │   ├── camera/                 # OpenCV camera acquisition and frame buffers
    │   │   ├── core/                   # Security, settings, SMTP email, Twilio SMS
    │   │   ├── db/                     # SQLAlchemy models, sessions, repositories
    │   │   ├── emergency/              # Emergency alert dispatcher and acoustic sirens
    │   │   ├── gaze/                   # 9-point calibration, Kalman filter, mapper
    │   │   ├── message/                # Sentence builder, virtual keyboard, templates
    │   │   ├── models/                 # Relational database table schemas
    │   │   ├── prediction/             # Sub-2ms N-gram next-word prediction engine
    │   │   ├── tts/                    # pyttsx3 offline speech & Kannada neural TTS
    │   │   ├── vision/                 # MediaPipe FaceLandmarker pipeline & extractor
    │   │   └── websocket/              # Telemetry hub for live caregiver broadcasts
    │   │
    │   └── data/calibration/           # Stored 9-point calibration profiles (.json)
    │
    ├── frontend/                       # React + TypeScript Frontend
    │   ├── package.json                # Frontend dependencies
    │   ├── vite.config.ts              # Vite development and build settings
    │   ├── tailwind.config.js          # Tailwind CSS styling configuration
    │   ├── index.html                  # Main Web Portal entry page
    │   ├── caregiver.html              # Caregiver Monitoring Station interface
    │   ├── standalone.html             # Standalone patient communication board
    │   └── src/
    │       ├── main.tsx                # Application entry point
    │       ├── App.tsx                 # Root UI component
    │       └── components/             # Patient board, cards, dwell rings, cursors
    │
    └── tests/backend/                  # 76 Unit and Integration Tests (pytest)
```

---

## 10. Installation Requirements

### Hardware Requirements
- **Processor:** Standard Intel Core i5 / AMD Ryzen 5 (or higher). No discrete GPU required.
- **Memory (RAM):** 4 GB minimum (8 GB recommended).
- **Camera:** Standard 720p or 1080p USB webcam @ 30 FPS.
- **Display:** 1080p Full HD monitor (1920 $\times$ 1080 recommended).

### Software Prerequisites
- **Operating System:** Windows 10/11, macOS, or Ubuntu Linux (Windows 10/11 recommended).
- **Python:** Version `3.10` or higher (`Python 3.12` recommended).
- **Node.js & npm:** Node.js version `18.x` or higher (for frontend development).
- **Web Browser:** Google Chrome or Microsoft Edge (supporting WebSocket streams).

---

## 11. Installation and Setup Instructions

### Step 1: Clone the Repository
```bash
git clone https://github.com/Arathi-HM/AI-BLINK-COMMUNICATION-SYSTEM.git
cd AI-BLINK-COMMUNICATION-SYSTEM
```

### Step 2: Configure Python Virtual Environment
```powershell
# Navigate to the backend directory
cd EyeSpeakAI\EyeSpeakAI\backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows PowerShell:
.\venv\Scripts\Activate.ps1
# On Windows Command Prompt:
.\venv\Scripts\activate.bat
# On Linux / macOS:
source venv/bin/activate
```

### Step 3: Install Backend Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables (Optional)
Copy the example environment configuration to set up optional SMTP email and SMS notifications:
```bash
cd ..
copy .env.example .env
```
*(Core eye tracking, intentional blink selection, and offline Text-to-Speech function completely without requiring external API keys).*

### Step 5: Install Frontend Dependencies (Optional for Dev Mode)
```bash
cd frontend
npm install
cd ..
```

---

## 12. How to Run the Project

### Method 1: One-Click Desktop Launcher (Recommended)
From the `EyeSpeakAI/EyeSpeakAI/` folder, run:
```powershell
python run_app.py
```
*Or double-click `launch_app.bat` in Windows File Explorer.*  
This automatically starts the Uvicorn backend server on `http://127.0.0.1:8000/` and opens a dedicated, frameless desktop application window.

### Method 2: Manual Terminal Startup
```powershell
# In terminal 1 (Backend Server):
cd EyeSpeakAI\EyeSpeakAI\backend
.\venv\Scripts\activate
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
Once the server is running, open your web browser and navigate to:
- **Unified Portal:** [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- **Patient Communication Board:** [http://127.0.0.1:8000/board](http://127.0.0.1:8000/board)
- **Caregiver Live Station:** [http://127.0.0.1:8000/caregiver](http://127.0.0.1:8000/caregiver)
- **Interactive OpenAPI Docs:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### Method 3: Running Subsystem Diagnostic Tools
Verify each hardware and algorithmic module independently:
```powershell
cd EyeSpeakAI\EyeSpeakAI\backend
.\venv\Scripts\activate

# Test Webcam Video Ingestion
python test_webcam.py --automated

# Test MediaPipe Face & Iris Extraction
python test_vision.py --automated

# Test Intentional Blink Detection Engine
python test_blink.py --automated

# Run Interactive 9-Point Calibration
python test_calibration.py --automated

# Test Adaptive Kalman Filter Gaze Tracking
python test_gaze.py --automated

# Test Offline Text-to-Speech Engine
python test_tts.py --automated

# Test Emergency Communication System
python test_emergency.py --automated
```

### Method 4: Running Automated Pytest Suite
Execute the automated test suite covering all 76 unit and integration test cases:
```powershell
cd EyeSpeakAI\EyeSpeakAI
$env:PYTHONPATH="backend"
& "backend\venv\Scripts\pytest.exe" tests/backend -v
```

---

## 13. Expected Output

| Interface / Subsystem | Visual Representation | Description |
|---|---|---|
| **Patient Communication Board** | Screen grid divided into 4 semantic categories (Needs, Health, Quick Talk, Emergency) | Smooth gaze cursor follows user fixation. Looking at a card for 400 ms displays an animated circular progress ring priming the card into a highlighted `READY` state. An intentional blink (220–850 ms) commits selection with immediate acoustic feedback. |
| **Virtual Keyboard & Composition** | Alphanumeric grid with autocomplete prediction bar | Formulation of custom phrases using gaze and blink selection with predictive next-word suggestions. Selected phrases are vocalized through offline speech output. |
| **Caregiver Live Dashboard** | Web interface displaying real-time patient status feed | Displays active patient gaze coordinates, active card category, interaction history timestamps, and communication logs over WebSockets. |
| **Emergency Distress Dispatch** | High-priority acoustic siren and flashing visual strobe | Instant visual strobe banner flashes on the caregiver monitor within 450 ms of emergency card confirmation, accompanied by an audible warning chime until acknowledged. |

---

## 14. Advantages

1. **Economic Democratization:** Reduces assistive technology deployment cost from over \$10,000 USD down to standard consumer webcams ($<\$40$), making assistive communication accessible in public hospitals and developing regions.
2. **Elimination of the Midas Touch Dilemma:** Decoupling spatial gaze dwelling from voluntary blink confirmation allows users to freely inspect and read on-screen options without fear of committing accidental selections.
3. **Robust Involuntary Reflex Rejection:** Temporal duration hysteresis prevents natural corneal lubricating blinks and sensor noise spikes from triggering false commands ($>98\%$ reflex rejection).
4. **Physiological Tremor Suppression:** The 2D adaptive Kalman filter eliminates ocular micro-saccadic coordinate jitter ($85.5\%$ attenuation), ensuring stable target acquisition on small cards.
5. **Zero Cloud Dependency for Core Communication:** All computer vision processing, blink classification, coordinate mapping, and speech synthesis operate completely offline without transmitting private video frames over external networks.
6. **Bilingual and Regional Inclusivity:** Integrated support for English and Kannada speech synthesis broadens communication access for non-Anglophone patient populations.
7. **Integrated Remote Patient Safety:** The bi-directional WebSocket telemetry bridge ensures locked-in patients can summon emergency assistance even when caregivers are outside the room.

---

## 15. Future Enhancements

- **Active Infrared Nocturnal Illumination:** Integrating low-cost 850 nm active infrared LED arrays to maintain gaze tracking accuracy in pitch-black nocturnal hospital environments ($<80\text{ lux}$).
- **Unsupervised Online Calibration:** Developing continuous auto-calibration routines that silently update polynomial gaze mapping weights based on implicit user fixation during successful card selections.
- **Hybrid Brain-Computer Interface (BCI) Fusion:** Combining electroencephalography (EEG) P300 event-related potentials or electrooculography (EOG) signals with webcam tracking for patients with partial oculomotor ophthalmoplegia.
- **Multilingual Expansion:** Expanding offline neural speech synthesis dictionaries to include additional regional Indian languages such as Hindi, Tamil, and Telugu.
- **Longitudinal Multi-Center Clinical Trials:** Conducting extended clinical trials in palliative care and ALS rehabilitation wards to assess longitudinal user adaptation.

---

## 16. Conclusion

**EyeSpeakAI** presents a low-cost, real-time, multi-modal, non-invasive assistive communication system that addresses the fundamental challenges of Locked-in Syndrome. By coupling Google MediaPipe 468-point facial mesh perception with an adaptive 2D constant-velocity Kalman filter, the system achieves sub-pixel gaze tracking precision while attenuating micro-saccadic tremor by $85.5\%$. The deterministic dual-factor selection paradigm overcomes the pervasive "Midas Touch" problem by combining 400 ms spatial dwell priming with intentional EAR blink confirmation (220–850 ms), reliably rejecting involuntary reflex blinks and resting eyelid closures.

Operating with an end-to-end processing latency of $\le 24.1\text{ ms}$ ($>40\text{ FPS}$) on standard commodity CPUs without specialized infrared hardware or GPUs, the platform combines predictive phrase composition, multilingual Text-to-Speech synthesis in English and Kannada, and real-time remote caregiver WebSocket telemetry with emergency dispatch. EyeSpeakAI demonstrates how intelligent, accessible computer-vision frameworks can restore communicative autonomy, protect patient dignity, and enhance healthcare safety for individuals with profound motor disabilities.

---

## 📄 License & Attribution

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.  
Developed by **Arathi-HM** and the **EyeSpeakAI Team**.
