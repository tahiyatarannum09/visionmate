@echo off
title VisionMate Auto-Start Setup
color 0B

echo ===================================================
echo   VisionMate - Persistence Setup
echo   This will make VisionMate start automatically
echo   every time you turn on your laptop.
echo ===================================================
echo.

:: Get current directory
set "PROJECT_DIR=%~dp0"
:: Remove trailing backslash
set "PROJECT_DIR=%PROJECT_DIR:~0,-1%"

:: Build the path to the startup script
set "STARTUP_SCRIPT=%PROJECT_DIR%\START_VISIONMATE_AUTO.bat"

echo Creating startup script...
(
echo @echo off
echo cd /d "%PROJECT_DIR%"
echo echo Starting VisionMate Service...
echo python visionmate_final.py
) > "%STARTUP_SCRIPT%"

echo.
echo Adding to Windows Startup folder...
set "TEMP_VBS=%temp%\create_shortcut.vbs"
(
echo Set oWS = WScript.CreateObject^("WScript.Shell"^)
echo sLinkFile = oWS.ExpandEnvironmentStrings^("%%APPDATA%%\Microsoft\Windows\Start Menu\Programs\Startup\VisionMate.lnk"^)
echo Set oLink = oWS.CreateShortcut^(sLinkFile^)
echo oLink.TargetPath = "%STARTUP_SCRIPT%"
echo oLink.WorkingDirectory = "%PROJECT_DIR%"
echo oLink.Description = "Starts VisionMate Spectacles Automatically"
echo oLink.IconLocation = "shell32.dll, 43"
echo oLink.Save
) > "%TEMP_VBS%"

cscript /nologo %TEMP_VBS%
del %TEMP_VBS%

echo.
echo ===================================================
echo   SUCCESS! VisionMate is now persistent.
echo.
echo   1. VisionMate will start automatically on login.
echo   2. It will speak "VisionMate ready" when started.
echo   3. Your pairing code is fixed at: 123456
echo ===================================================
echo.
pause
