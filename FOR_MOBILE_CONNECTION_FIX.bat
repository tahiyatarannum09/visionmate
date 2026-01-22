@echo off
:: This script MUST be run as Administrator to work!
:: It will open port 5002 to allow your phone to connect.

echo.
echo ===================================================
echo     VISIONMATE - MOBILE CONNECTIVITY FIXER
echo ===================================================
echo.
echo [STEP 1] Opening Firewall Port 5002...
netsh advfirewall firewall add rule name="VisionMate_UDP" dir=in action=allow protocol=UDP localport=5002
netsh advfirewall firewall add rule name="VisionMate_TCP" dir=in action=allow protocol=TCP localport=5002

echo.
echo [STEP 2] Adding Legacy App IP (10.218.158.197) to Wi-Fi...
:: This makes your old app work even if your new IP is different!
netsh interface ipv4 add address "Wi-Fi" 10.218.158.197 255.255.0.0

echo.
echo [STEP 3] Setting Local Network to 'Private' (Required for Discovery)...
powershell -Command "Get-NetConnectionProfile | Set-NetConnectionProfile -NetworkCategory Private"

echo.
echo [STEP 4] Current Network Info:
ipconfig | findstr /c:"IPv4 Address"

echo.
echo ===================================================
echo   FIX COMPLETE! 
echo   Please RE-RUN your mobile app now.
echo ===================================================
echo.
pause
