@echo off
REM VisionMate Mobile App Setup and Build Script (Windows)
REM This script sets up and builds the React Native mobile application

title VisionMate Mobile App Setup

echo =========================================
echo VisionMate Mobile App Setup ^& Build
echo =========================================
echo.

REM Check if Node.js is installed
where node >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo X Node.js is not installed!
    echo Please install Node.js from: https://nodejs.org/
    pause
    exit /b 1
)

echo [OK] Node.js installed
node --version
echo [OK] npm installed
call npm --version
echo.

REM Navigate to mobile app directory
cd VisionMateApp
if %ERRORLEVEL% NEQ 0 (
    echo X VisionMateApp directory not found!
    pause
    exit /b 1
)

echo Installing npm dependencies...
echo This may take a few minutes...
echo.
call npm install

if %ERRORLEVEL% NEQ 0 (
    echo X npm install failed!
    pause
    exit /b 1
)

echo.
echo =========================================
echo Build Options:
echo =========================================
echo 1. Run on Android (development)
echo 2. Build Android APK (release)
echo 3. Skip build (dependencies only)
echo.

set /p choice="Choose an option (1-3): "

if "%choice%"=="1" goto android_dev
if "%choice%"=="2" goto android_release
if "%choice%"=="3" goto skip_build

echo Invalid option!
pause
exit /b 1

:android_dev
echo.
echo Running on Android (development)...
echo.
echo Make sure:
echo   - Android device is connected via USB
echo   - USB debugging is enabled
echo   - Or Android emulator is running
echo.
call npm run android
goto end

:android_release
echo.
echo Building Android APK (release)...
echo.
cd android
if exist gradlew.bat (
    call gradlew.bat assembleRelease
) else (
    echo X gradlew.bat not found!
    echo Please ensure Android SDK is installed
    pause
    exit /b 1
)
echo.
echo [OK] APK built successfully!
echo Location: android\app\build\outputs\apk\release\app-release.apk
echo.
cd ..
goto end

:skip_build
echo.
echo [OK] Dependencies installed!
echo.
echo You can now run the app manually:
echo   - Android: npm run android
echo.
goto end

:end
echo.
echo =========================================
echo [OK] Setup Complete!
echo =========================================
echo.
pause
