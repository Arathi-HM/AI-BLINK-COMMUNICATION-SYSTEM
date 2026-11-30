# EyeSpeakAI – Developer Setup Guide

## 1. System Requirements
- **OS**: Windows 10/11, macOS 12+, or Ubuntu 20.04+
- **Python**: Version 3.10 or higher
- **Node.js**: Version 18.x or higher, with npm
- **Hardware**: Standard HD Webcam (720p or 1080p recommended)

---

## 2. Setting Up the Environment

### A. Clone and Environment Setup
Copy the sample environment configuration:
```bash
cp .env.example .env
```

### B. Backend Setup (FastAPI & Python)
1. Open a terminal in the `backend/` directory:
   ```bash
   cd backend
   ```
2. Create and activate a virtual environment:
   - **Windows (PowerShell)**:
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux**:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```
3. Install Python dependencies:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```
4. Start the backend development server:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```
5. Verify backend health check:
   Open browser at: `http://localhost:8000/health` or `http://localhost:8000/docs` (Swagger UI).

### C. Frontend Setup (React + Vite + Tailwind CSS)
1. Open a terminal in the `frontend/` directory:
   ```bash
   cd frontend
   ```
2. Install npm dependencies:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
4. Open your browser at `http://localhost:5173`.

---

## 3. Running Backend Tests
Execute unit and integration tests using pytest:
```bash
cd backend
pytest -v
```
