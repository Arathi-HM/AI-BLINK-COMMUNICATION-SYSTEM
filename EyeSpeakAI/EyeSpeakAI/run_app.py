"""EyeSpeakAI - Unified Desktop Application Launcher.

Starts the FastAPI server backend and launches the integrated EyeSpeakAI
application window in a dedicated desktop app window.
"""

import os
import sys
import time
import subprocess
import webbrowser
from pathlib import Path

# Add backend directory to sys.path
BASE_DIR = Path(__file__).resolve().parent
BACKEND_DIR = BASE_DIR / "backend"
sys.path.insert(0, str(BACKEND_DIR))

def launch_app():
    print("=" * 60)
    print(" EyeSpeakAI – Integrated Eye Communication Assistant")
    print("=" * 60)
    print("Starting EyeSpeakAI Unified Server on http://localhost:8000 ...")

    # Start Uvicorn server in subprocess
    python_exe = BACKEND_DIR / "venv" / "Scripts" / "python.exe"
    if not python_exe.exists():
        python_exe = Path(sys.executable)

    server_process = subprocess.Popen(
        [
            str(python_exe),
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            "8000",
        ],
        cwd=str(BACKEND_DIR),
    )

    # Wait for server startup
    time.sleep(1.8)

    app_url = "http://127.0.0.1:8000/"
    print(f"Launching EyeSpeakAI Application Window ({app_url}) ...")

    # Try launching in Chrome/Edge App Mode (Frameless dedicated window)
    launched_dedicated = False
    edge_paths = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]

    for browser_exe in edge_paths:
        if os.path.exists(browser_exe):
            try:
                subprocess.Popen([browser_exe, f"--app={app_url}", "--window-size=1440,900"])
                launched_dedicated = True
                print(f"Launched dedicated desktop application window via {Path(browser_exe).name}.")
                break
            except Exception:
                pass

    if not launched_dedicated:
        webbrowser.open(app_url)
        print("Opened EyeSpeakAI in standard desktop browser.")

    print("\nEyeSpeakAI is running.")
    print("Press Ctrl+C in this terminal to shut down the server.\n")

    try:
        server_process.wait()
    except KeyboardInterrupt:
        print("\nShutting down EyeSpeakAI server...")
        server_process.terminate()
        server_process.wait()
        print("EyeSpeakAI closed successfully.")

if __name__ == "__main__":
    launch_app()