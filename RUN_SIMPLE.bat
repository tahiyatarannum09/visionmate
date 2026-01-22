@echo off
echo ============================================================
echo   SMART SPECTACLES - SIMPLE VERSION
echo   (No Browser Permissions Needed!)
echo ============================================================
echo.
echo Installing required package...
pip install opencv-python --quiet
echo.
echo Starting camera server...
echo.
python smart_spectacles_simple.py
