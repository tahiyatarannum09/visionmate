@echo off
title VisionMate Public Access (ngrok)
color 0B

echo ===================================================
echo   VISIONMATE - PUBLIC INTERNET ACCESS
echo ===================================================
echo.
echo   1. Starting Server on Port 5002...
echo   2. You will need to run 'ngrok http 5002' in another window
echo      to get a public URL like https://xyz.ngrok-free.app
echo.
echo   PRIVACY NOTE: Only YOU (on this laptop) can control the camera.
echo   The viewer is read-only.
echo.

python visionmate_server.py

pause
