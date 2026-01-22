@echo off
title OrbitShare - Camera Streaming Platform
color 0A
cls

echo ========================================================
echo        ORBITSHARE - Live Camera Streaming
echo ========================================================
echo.

REM Get local IP address
echo [Step 1/3] Detecting your IP address...
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /c:"IPv4 Address"') do (
    set IP=%%a
    goto :ip_found
)
:ip_found
set IP=%IP:~1%
echo    Your IP: %IP%
echo.

echo [Step 2/3] Installing dependencies...
pip install flask flask-socketio pyopenssl --quiet
if %errorlevel% neq 0 (
    echo    ERROR: Failed to install dependencies!
    pause
    exit /b 1
)
echo    Dependencies installed successfully!
echo.

echo [Step 3/3] Starting OrbitShare Server...
echo.
echo ========================================================
echo              ACCESS YOUR APPLICATION
echo ========================================================
echo.
echo    Landing Page (Main Hub):
echo       https://%IP%:5050
echo       https://localhost:5050
echo.
echo    Direct Access:
echo    - Create Session: Visit the landing page and click "Start Broadcasting"
echo    - Mobile Camera: Scan QR code or use the mobile link
echo    - Viewer: Open viewer link to watch the stream
echo    - File Transfer: https://%IP%:5050/files
echo.
echo ========================================================
echo    Press Ctrl+C to stop the server
echo ========================================================
echo.

REM Auto-open browser to landing page
timeout /t 2 /nobreak >nul
start https://localhost:5050

REM Start the application
python app.py

if %errorlevel% neq 0 (
    echo.
    echo ========================================================
    echo    ERROR: Application crashed!
    echo ========================================================
    pause
)
