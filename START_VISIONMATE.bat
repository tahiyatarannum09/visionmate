@echo off
title VisionMate - Privacy-First Camera Streaming
color 0A

echo.
echo ========================================
echo        VisionMate Camera System
echo   Privacy-First Streaming for Blind Users
echo ========================================
echo.

:: Get IP Address
echo Detecting network...
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /c:"IPv4"') do (
    for /f "tokens=1" %%b in ("%%a") do set IP=%%b
)

:: Remove leading space if present
set IP=%IP: =%

echo.
echo ========================================
echo   YOUR LOCAL IP: %IP%
echo ========================================
echo.
echo SECURITY FEATURES:
echo   [x] End-to-End Encryption (AES-256-GCM)
echo   [x] Single Device Lock (No third parties)
echo   [x] Auto Camera-Off on Minimize
echo   [x] Instant Privacy Toggle
echo.
echo ========================================
echo.
echo STEP 1: Open Chrome on THIS laptop
echo         http://localhost:5002
echo.
echo STEP 2: Note the 6-DIGIT PAIRING CODE shown
echo.
echo STEP 3: On mobile (same WiFi), open:
echo         http://%IP%:5002/viewer?code=XXXXXX
echo         (Replace XXXXXX with pairing code)
echo.
echo ========================================
echo.
echo Starting VisionMate server...
echo Press Ctrl+C to stop
echo.

python visionmate_server.py

pause
