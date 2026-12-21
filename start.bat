@echo off
REM ==========================================================
REM  Smart Study Planner - One-Click Start (Windows)
REM  1. Creates the Python virtual environment (first run only)
REM  2. Installs the required packages (first run only)
REM  3. Creates .env from .env.example if it is missing
REM  4. Starts the website at http://127.0.0.1:5000
REM ==========================================================
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo Python is not installed. Please install Python 3.10+ from https://www.python.org/downloads/
    echo IMPORTANT: tick "Add Python to PATH" during installation.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/2] Creating virtual environment...
    python -m venv .venv
    echo [2/2] Installing packages, please wait...
    ".venv\Scripts\python.exe" -m pip install --upgrade pip
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
)

if not exist ".env" (
    copy ".env.example" ".env" >nul
    echo Created .env - add your GEMINI_API_KEY inside it to enable live AI.
)

if not exist "database\smart_study_planner.db" (
    ".venv\Scripts\python.exe" migrate.py fresh
    ".venv\Scripts\python.exe" migrate.py demo
)

start "" http://127.0.0.1:5000
".venv\Scripts\python.exe" run.py
pause
