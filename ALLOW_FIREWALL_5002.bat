@echo off
echo ========================================
echo   VisionMate - Firewall Configuration
echo ========================================
echo.
echo This will allow port 5002 through Windows Firewall
echo.
pause

netsh advfirewall firewall delete rule name="VisionMate Port 5002" protocol=TCP localport=5002
netsh advfirewall firewall add rule name="VisionMate Port 5002" dir=in action=allow protocol=TCP localport=5002

echo.
echo ========================================
echo   Firewall Rule Added Successfully!
echo ========================================
echo.
echo Port 5002 is now accessible from mobile devices
echo.
pause
