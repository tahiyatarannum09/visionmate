@echo off
echo ==========================================
echo      Starting OrbitShare App...
echo ==========================================

echo [1/2] Checking and Installing Dependencies...
python -m pip install -r requirements.txt

echo.
echo [2/2] Launching Application...
python desktop.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
    echo    ERROR: Application Crashed!
    echo !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
    pause
    exit /b %ERRORLEVEL%
)

pause
