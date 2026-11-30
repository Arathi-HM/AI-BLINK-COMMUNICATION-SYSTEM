@echo off
title EyeSpeakAI - Integrated Eye Communication Assistant
echo ========================================================
echo Starting EyeSpeakAI Integrated Desktop Application...
echo ========================================================
cd /d "%~dp0"
backend\venv\Scripts\python.exe run_app.py
pause
