@echo off
echo ============================================================
echo   VisionMate WiFi Direct Mode
echo   Creating Laptop WiFi Hotspot - NO ROUTER NEEDED
echo ============================================================
echo.
echo This will:
echo 1. Create WiFi hotspot on YOUR LAPTOP
echo 2. Mobile connects DIRECTLY to laptop
echo 3. No internet or router required!
echo.
pause
echo.

REM Check for administrator privileges
net session >nul 2>&1
if %errorLevel% == 0 (
    echo [OK] Running as Administrator
    echo.
) else (
    echo [ERROR] Not running as Administrator!
    echo.
    echo Please:
    echo 1. Right-click this file
    echo 2. Select "Run as administrator"
    echo.
    pause
    exit
)

echo Starting WiFi Direct server...
echo.

python visionmate_wifi_direct.py

pause
