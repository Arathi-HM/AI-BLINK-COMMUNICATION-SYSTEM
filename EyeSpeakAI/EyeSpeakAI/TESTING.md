# EyeSpeakAI – Testing & Quality Assurance Guide

> **Scope Notice:** This document outlines test procedures and automated verification tools for the EyeSpeakAI system.

---

## 🧪 Automated Pytest Test Suite

The backend test suite contains **76 automated unit and integration tests** covering all 14 core system modules.

### Running Pytest

```powershell
cd c:\Users\admin\Desktop\EyeSpeakAI
$env:PYTHONPATH="backend"
& "backend\venv\Scripts\pytest.exe" tests/backend -v
```

### Test Suite Coverage Summary

| Module | Test File | Test Count | Status |
|---|---|---|---|
| **Webcam Acquisition** | `tests/backend/test_camera.py` | 6 | ✅ PASSED |
| **MediaPipe Vision Pipeline** | `tests/backend/test_vision.py` | 6 | ✅ PASSED |
| **Intentional Blink Detector** | `tests/backend/test_blink.py` | 7 | ✅ PASSED |
| **Gaze Mapper & Calibration** | `tests/backend/test_gaze.py` | 5 | ✅ PASSED |
| **Kalman Filter & Gaze Estimator** | `tests/backend/test_gaze_estimator.py` | 5 | ✅ PASSED |
| **Selection State Machine** | `tests/backend/test_state_machine.py` | 7 | ✅ PASSED |
| **Message Builder & Templates** | `tests/backend/test_message_builder.py` | 11 | ✅ PASSED |
| **AI Prediction Engine** | `tests/backend/test_prediction.py` | 7 | ✅ PASSED |
| **Text-to-Speech Engine** | `tests/backend/test_tts.py` | 5 | ✅ PASSED |
| **Emergency Communication** | `tests/backend/test_emergency.py` | 3 | ✅ PASSED |
| **Relational Database ORM** | `tests/backend/test_database.py` | 6 | ✅ PASSED |
| **System Performance Analytics** | `tests/backend/test_analytics.py` | 2 | ✅ PASSED |
| **WebSocket & Caregiver Endpoint** | `tests/backend/test_websocket.py` | 3 | ✅ PASSED |
| **Health & Core REST API** | `tests/backend/test_health.py` | 3 | ✅ PASSED |
| **Total Test Suite** | -- | **76** | **100% PASSED** |

---

## 🛠️ Executable Subsystem Test Tools

Each subsystem includes a standalone executable test tool in the `backend/` directory featuring both HUD telemetry visualization and `--automated` non-interactive test modes:

```powershell
cd backend
.\venv\Scripts\activate

# Run individual automated tests:
python test_webcam.py --automated
python test_vision.py --automated
python test_blink.py --automated
python test_calibration.py --automated
python test_gaze.py --automated
python test_integrated_board.py --automated
python test_message_builder.py --automated
python test_prediction.py --automated
python test_tts.py --automated
python test_emergency.py --automated
python test_analytics.py --automated
```
