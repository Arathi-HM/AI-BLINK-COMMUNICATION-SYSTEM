# EyeSpeakAI – AI-Powered Gaze & Intentional Blink Communication System

> **Assistive Technology Disclaimer:**  
> **IMPORTANT:** EyeSpeakAI is an assistive communication prototype designed to enable locked-in patients to express needs and communicate with caregivers using eye gaze tracking and voluntary blink confirmation. **This system is NOT a medical diagnostic device, clinical monitor, or life-support apparatus.** It detects explicit user interaction events only and does NOT automatically detect medical emergencies.

---

## 🌟 Key Features & Capabilities

- **Real-Time Computer Vision Pipeline**: Powered by MediaPipe FaceMesh for sub-pixel iris and eye contour extraction.
- **Intentional Blink Detection**: Geometric Eye Aspect Ratio (EAR) filtering discriminating between natural involuntary blinks, noise, and intentional voluntary selection blinks.
- **2D Adaptive Kalman Filter Gaze Smoothing**: Eliminates micro-fixation jitter while maintaining instant responsiveness during saccades.
- **Strict Dual-Factor Selection Safety**: Gaze dwell primes items into `READY` state, but **only an intentional blink commits selection**, preventing accidental "Midas Touch" selections.
- **Stateful Message Builder & Templates**: Real-time sentence composition with deterministic grammar rules, virtual keyboard, and multi-level undo stack.
- **Sub-2ms AI Prediction Module**: Instant autocomplete and next-word suggestions with guaranteed offline rule-based fallbacks.
- **Live Caregiver Dashboard**: Real-time monitoring dashboard with WebSocket telemetry, emergency alert strobes, acoustic alarms, and caregiver response tracking.
- **Native Offline Text-to-Speech (TTS)**: Sequential speech synthesis queue with duplicate phrase suppression and caregiver replay.
- **SQLite + SQLAlchemy ORM Database**: Relational persistence for patients, caregivers, calibrations, sessions, blink/gaze events, and messages.
- **System Performance Analytics**: Non-medical interface interaction efficiency metrics and visual frequency charts.

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- **Operating System**: Windows 10/11, macOS, or Linux.
- **Python**: Version `3.10` or higher (`3.12` recommended).
- **Hardware**: Standard USB webcam (720p/1080p @ 30 FPS).

### 2. Environment Setup

```powershell
# Navigate to backend directory
cd backend

# Activate virtual environment
.\venv\Scripts\activate

# Install dependencies (if not already installed)
pip install -r requirements.txt
```

### 3. Launching the System Server

Start the FastAPI application backend:

```powershell
# From backend directory with venv activated
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 🔐 Clinical Authentication System (Email & Phone OTP)

EyeSpeakAI features a real clinical authentication system supporting dual-channel registration and verification:

- **Option A (Email)**: Dispatches secure 6-digit OTP codes via Gmail SMTP STARTTLS (port 587).
- **Option B (Phone Number)**: Dispatches secure 6-digit OTP codes via Twilio SMS REST API.
- **5-Point Dynamic Password Policy**: Enforces 8+ characters, uppercase, lowercase, digit, and special character.
- **Multi-Identifier Login**: Users can log in using their **Username**, **Email**, or **Phone Number**.
- **Self-Service Forgot Password**: Recovers access via 6-digit OTP sent to verified Email or Phone.

### Pre-Seeded Clinical Demo Accounts (Instant Access)

| Role | Username | Email | Phone | Password |
|---|---|---|---|---|
| **Patient** | `patient` | `patient@eyespeak.local` | `+1 (555) 019-0101` | `Patient@123` |
| **Caregiver** | `caregiver` | `caregiver@eyespeak.local` | `+1 (555) 019-0204` | `Caregiver@123` |
| **Doctor / Clinician** | `doctor` | `doctor@eyespeak.local` | `+1 (555) 019-0501` | `Doctor@123` |

### Setting up Real Email & SMS Dispatch (.env)

Copy `.env.example` to `.env` and fill in your credentials:

#### 1. Gmail SMTP Setup (For Real Email OTP)
1. Go to your Google Account security settings: [https://myaccount.google.com/security](https://myaccount.google.com/security)
2. Ensure **2-Step Verification** is turned ON.
3. Create an **App Password** at: [https://myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
4. Add to `.env`:
   ```ini
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USERNAME=your_email@gmail.com
   SMTP_PASSWORD=your_16_char_google_app_password
   SMTP_FROM_EMAIL=your_email@gmail.com
   SMTP_FROM_NAME=EYESPEAK AI
   SMTP_TLS=True
   ```

#### 2. Twilio SMS Setup (For Real Phone OTP)
1. Sign up for a Twilio account: [https://www.twilio.com/](https://www.twilio.com/)
2. Get your **Account SID** and **Auth Token** from the Twilio Console.
3. Obtain a Twilio phone number with SMS capability.
4. Add to `.env`:
   ```ini
   TWILIO_ACCOUNT_SID=ACXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
   TWILIO_AUTH_TOKEN=your_twilio_auth_token
   TWILIO_PHONE_NUMBER=+15551234567
   ```

#### 3. Diagnostic Testing
Test your credentials without registering new accounts:
- **Email test**: `POST http://localhost:8000/api/test-email` with JSON `{"email": "recipient@example.com"}`
- **SMS test**: `POST http://localhost:8000/api/test-sms` with JSON `{"phone": "+15550192834"}`

---

## 🖥️ User Interfaces & Web Endpoints

Once the backend server is running at `http://localhost:8000`:

| Interface | URL | Description |
|---|---|---|
| **EyeSpeak AI Web Portal** | `http://localhost:8000/` | Unified clinical portal with Authentication, Patient Board, and Dashboards. |
| **Patient Communication Board** | `http://localhost:8000/board` | Accessible patient interface with gaze cursor, dwell ring, and virtual keyboard. |
| **Caregiver Live Station** | `http://localhost:8000/caregiver` | Real-time monitoring dashboard with live communication feed, emergency alerts, and analytics. |
| **Interactive API Documentation** | `http://localhost:8000/docs` | OpenAPI / Swagger interactive endpoint testing suite. |
| **WebSocket Telemetry Stream** | `ws://localhost:8000/ws/telemetry` | Bi-directional JSON telemetry hub bridging patient state and caregiver dashboards. |

---

## 🧪 Running Diagnostic Test Tools

EyeSpeakAI includes executable verification tools for each subsystem in the `backend/` directory:

```powershell
cd backend
.\venv\Scripts\activate

# 1. Test Webcam Acquisition
python test_webcam.py --automated

# 2. Test Computer Vision & Iris Extraction
python test_vision.py --automated

# 3. Test Intentional Blink Detector
python test_blink.py --automated

# 4. Run 9-Point Interactive Gaze Calibration
python test_calibration.py --automated

# 5. Test Real-Time Gaze Estimator & Kalman Filter
python test_gaze.py --automated

# 6. Test Integrated End-to-End System
python test_integrated_board.py --automated

# 7. Test Message Builder & Templates
python test_message_builder.py --automated

# 8. Test AI Prediction Engine
python test_prediction.py --automated

# 9. Test Offline Text-to-Speech Engine
python test_tts.py --automated

# 10. Test Emergency Communication Mechanism
python test_emergency.py --automated

# 11. Test System Analytics & Performance Metrics
python test_analytics.py --automated
```

---

## 🔬 Running the Automated Pytest Suite

To execute the complete automated test suite (76 unit and integration tests):

```powershell
# Set PYTHONPATH and execute pytest
$env:PYTHONPATH="backend"
& "backend\venv\Scripts\pytest.exe" tests/backend -v
```

---

## 🛡️ Privacy & Safety Commitments

1. **Zero External Frame Streaming**: Raw webcam video frames are processed entirely in memory on the local machine and are **never** stored on disk or transmitted across network services.
2. **Deterministic Fallbacks**: Communication capabilities do not require an active internet connection or external cloud AI service keys.
3. **Explicit Selections Only**: System alerts represent explicit user interactions and must not be used as automated life-safety monitors.
