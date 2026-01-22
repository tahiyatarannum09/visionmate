@echo off
title VisionMate Spectacles - Headless Mode
color 0A

echo ============================================================
echo   VisionMate Spectacles Server - HEADLESS MODE
echo   For Blind Users - Audio Announcements
echo ============================================================
echo.
echo Installing text-to-speech module...
pip install pyttsx3
echo.
echo Starting spectacles server...
echo.

python visionmate_spectacles.py

pause
