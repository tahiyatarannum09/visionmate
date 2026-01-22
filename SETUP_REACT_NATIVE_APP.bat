@echo off
echo ============================================================
echo   VisionMate React Native App - Quick Setup
echo ============================================================
echo.
echo Installing dependencies...
echo.

cd VisionMateApp

echo Step 1: Installing npm packages...
call npm install

echo.
echo.
echo ============================================================
echo   SETUP COMPLETE!
echo ============================================================
echo.
echo NEXT STEPS:
echo.
echo 1. Start VisionMate Server (on laptop):
echo    python ..\visionmate_server.py
echo.
echo 2. Connect Android device via USB
echo    Enable USB Debugging in Android settings
echo.
echo 3. Run the app:
echo    npm run android
echo.
echo 4. On the app:
echo    - Enter server IP (shown on laptop)
echo    - Enter 6-digit pairing code
echo    - Tap CONNECT
echo.
echo ============================================================
pause
