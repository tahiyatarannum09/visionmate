@echo off
title VisionMate WiFi Direct
color 0E

REM Get the directory where this batch file is located
set "SCRIPT_DIR=%~dp0"

REM Change to that directory
cd /d "%SCRIPT_DIR%"

cls
echo ============================================================
echo   VisionMate WiFi Direct - Starting...
echo ============================================================
echo.
echo Checking admin rights...
net session >nul 2>&1
if %errorLevel% == 0 (
    echo [SUCCESS] Running as Administrator!
    echo.
    echo Working directory: %SCRIPT_DIR%
    echo.
    echo Starting VisionMate WiFi Direct server...
    echo.
    timeout /t 2 /nobreak >nul
    python "%SCRIPT_DIR%visionmate_correct.py"
) else (
    echo [ERROR] Not running as Administrator!
    echo.
    echo Please:
    echo 1. RIGHT-CLICK this file
    echo 2. Select "Run as administrator"
    echo 3. Click "Yes"
    echo.
)
pause
