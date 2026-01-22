@echo off
title OrbitShare Launcher
echo ==========================================
echo      Starting OrbitShare App...
echo ==========================================

echo [1/2] Checking and Installing Dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Failed to install dependencies. Please check your internet connection or Python installation.
    pause
    exit /b %errorlevel%
)

echo.
echo [2/2] Launching Application...
echo Open your browser to https://localhost:5050
start https://localhost:5050
python app.py

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] The application crashed. See the error message above.
)

pause
