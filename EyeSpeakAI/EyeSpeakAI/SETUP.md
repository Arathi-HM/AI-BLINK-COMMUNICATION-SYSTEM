# EyeSpeakAI – Setup & Developer Configuration Guide

> **Assistive Scope Notice:** EyeSpeakAI is an assistive human-computer interaction prototype for locked-in communication. It is not a medical diagnostic device.

---

## 🛠️ System Requirements

### Hardware Recommendations
- **Processor**: Intel Core i5 / AMD Ryzen 5 or better (Dual-core 2.0 GHz+ minimum).
- **RAM**: 8 GB RAM minimum.
- **Webcam**: Standard USB Webcam (720p at 30 FPS minimum; 1080p recommended).
- **Audio Output**: Internal speakers or connected sound card for Text-to-Speech synthesis and acoustic alert chimes.

### Software Dependencies
- **OS**: Windows 10/11, macOS 11+, or Ubuntu 20.04+.
- **Python**: Python 3.10 to 3.12 (`Python 3.12` installed in `backend/venv`).

---

## 📥 Step-by-Step Installation

### Step 1: Clone Repository & Create Virtual Environment

```powershell
# Open terminal in project root
cd c:\Users\admin\Desktop\EyeSpeakAI

# Create Python virtual environment inside backend directory (if re-creating)
python -m venv backend/venv

# Activate Virtual Environment (Windows PowerShell)
.\backend\venv\Scripts\activate
```

### Step 2: Install Required Python Packages

```powershell
pip install --upgrade pip
pip install fastapi uvicorn opencv-python mediapipe pyttsx3 sqlalchemy alembic pydantic pydantic-settings websockets httpx pytest
```

### Step 3: Configure Environment Variables

Copy `.env.example` to `.env` in the root directory:

```env
APP_NAME=EyeSpeakAI
APP_VERSION=0.1.0
ENVIRONMENT=development
DEBUG=true

BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
ALLOWED_CORS_ORIGINS=http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173

DATABASE_URL=sqlite:///./eyespeak.db

DEFAULT_CAMERA_INDEX=0
DEFAULT_DWELL_TIME_MS=1200
DEFAULT_BLINK_THRESHOLD_MS=350
DEFAULT_CONFIDENCE_THRESHOLD=0.65
```

---

## 🚀 Running the Server & Accessing UIs

### 1. Launch FastAPI Backend
```powershell
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 2. Access Interfaces
- **Patient Communication Board**: Open `http://localhost:8000/board` in Chrome, Edge, or Firefox.
- **Caregiver Live Dashboard**: Open `http://localhost:8000/caregiver` in any browser tab.

---

## 🗄️ Database Setup & Migrations

EyeSpeakAI uses **SQLite** with **SQLAlchemy 2.0** ORM. Database tables and demo seeder records (`P-101` patient profile & `Dr. Sarah Connor` caregiver profile) are initialized automatically upon application startup (`app.db.init_db.setup_database`).

To run manual schema migrations with Alembic:

```powershell
cd backend
alembic revision --autogenerate -m "Update schema"
alembic upgrade head
```
