@echo off
title VisionMate Spectacles - Starting
color 0A

REM Get script directory
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

cls
echo ============================================================
echo   VisionMate Spectacles - FINAL VERSION
echo   For Blind Users
echo ============================================================
echo.
echo Starting spectacles system...
echo.
timeout /t 2 /nobreak >nul

python visionmate_final.py

if errorlevel 1 (
    echo.
    echo [ERROR] Failed to start!
    echo Make sure Python and all dependencies are installed.
    pause
)
