"""EyeSpeakAI - FastAPI Application Entry Point.

Assistive communication prototype for locked-in patients.
Not a medical diagnostic device.
"""

import sys
try:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from app.core.config import settings
from app.api.v1.router import api_router
from app.db.init_db import setup_database
from app.websocket import ws_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize SQLite database tables, print SMTP Email OTP configuration diagnostics, and warm TTS cache."""
    setup_database()
    
    print("\n=======================================================")
    print("  EYESPEAK AI - REAL SMTP EMAIL OTP AUTHENTICATION     ")
    print("=======================================================")
    print(" [Backend SMTP Diagnostics]")
    for k, v in settings.smtp_diagnostics.items():
        print(f"   [STARTUP] {k}: {v}")
    print("=======================================================\n")

    # Warmup common Kannada phrases in background thread
    try:
        import threading
        from app.tts.kannada_tts import warm_common_kannada_phrases
        threading.Thread(target=warm_common_kannada_phrases, daemon=True).start()
    except Exception as e:
        print(f"   [STARTUP] Warning: Kannada TTS cache warmup error: {e}")

    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "EyeSpeakAI: AI-Powered Eye Gaze and Blink Communication System "
        "(Assistive prototype for locked-in patients; not a medical diagnostic device)."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Configure CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from fastapi.staticfiles import StaticFiles

# Mount API routes at both /api/v1 and /api for seamless frontend compatibility
app.include_router(api_router, prefix="/api/v1")
app.include_router(api_router, prefix="/api")

# Mount frontend directory for static assets
frontend_dir = Path(__file__).resolve().parent.parent.parent / "frontend"
if frontend_dir.exists():
    app.mount("/frontend", StaticFiles(directory=str(frontend_dir)), name="frontend")


@app.get("/", response_class=HTMLResponse, tags=["Master App"])
async def get_master_application():
    """Serve the complete EyeSpeakAI unified master single-page application."""
    frontend_dir = Path(__file__).resolve().parent.parent.parent / "frontend"
    index_path = frontend_dir / "index.html"

    if not index_path.exists():
        return HTMLResponse(
            content="<html><body><h2>EyeSpeakAI index.html master file not found.</h2></body></html>",
            status_code=404,
        )

    with open(index_path, "r", encoding="utf-8") as f:
        html_content = f.read()

    return HTMLResponse(content=html_content, status_code=200)


@app.get("/health", tags=["Monitoring"])
async def health_check():
    """Health check endpoint for monitoring uptime."""
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "version": settings.APP_VERSION,
        "firebase_configured": settings.is_firebase_configured,
    }


@app.get("/board", response_class=HTMLResponse, tags=["Patient Board"])
async def get_patient_board():
    """Serve the unified EyeSpeakAI application."""
    return await get_master_application()


@app.get("/caregiver", response_class=HTMLResponse, tags=["Caregiver Dashboard"])
async def get_caregiver_dashboard():
    """Serve the unified EyeSpeakAI application."""
    return await get_master_application()


@app.websocket("/ws/telemetry")
async def websocket_telemetry_endpoint(websocket: WebSocket, role: str = "caregiver"):
    """Real-time bi-directional WebSocket telemetry stream for patient and caregiver clients."""
    if role == "patient":
        await ws_manager.connect_patient(websocket)
        try:
            while True:
                data = await websocket.receive_json()
                await ws_manager.broadcast_to_caregivers(data)
        except WebSocketDisconnect:
            ws_manager.disconnect_patient(websocket)
    else:
        await ws_manager.connect_caregiver(websocket)
        try:
            while True:
                data = await websocket.receive_json()
                # Broadcast patient selection confirm or emergency alerts
                if data.get("type") in ("SELECTION_CONFIRMED", "EMERGENCY_ALERT", "TELEMETRY_UPDATE"):
                    await ws_manager.broadcast_to_caregivers(data)
        except WebSocketDisconnect:
            ws_manager.disconnect_caregiver(websocket)
