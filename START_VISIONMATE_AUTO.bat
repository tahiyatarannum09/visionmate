@echo off
title VisionMate Auto-Start Service
color 0A

:: This script is called automatically on Windows startup
:: It ensures VisionMate is running and accessible

cd /d "C:\Users\HP\Desktop\OrbitShare_v2_20260113_1401"

echo ===================================================
echo   VISIONMATE SERVICE 
echo   Time: %date% %time%
echo ===================================================

:: 1. Force close any stuck python processes from previous sessions
:: This ensures the camera and port 5002 are available
taskkill /F /IM python.exe /T >nul 2>&1

:: 2. Ensure firewall is open (just in case)
netsh advfirewall firewall add rule name="VisionMate 5002" dir=in action=allow protocol=TCP localport=5002 >nul 2>&1

:: 3. Assign Legacy IP (10.218.158.197) so the original APK works every time
:: Use skip-if-exists logic (errors are ignored)
netsh interface ipv4 add address "Wi-Fi" 10.218.158.197 255.255.0.0 >nul 2>&1

echo.
:start
echo Launching VisionMate Spectacles...
echo.

:: 3. Run the final production version
python visionmate_final.py

:: If it crashes, wait 5 seconds and restart
echo VisionMate stopped unexpectedly. Restarting in 5 seconds...
timeout /t 5
goto :start
