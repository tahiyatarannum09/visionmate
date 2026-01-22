@echo off
echo ========================================
echo   VisionMate - Firewall Configuration
echo ========================================
echo.
echo This will allow port 8080 through Windows Firewall
echo.
pause

netsh advfirewall firewall delete rule name="VisionMate Port 8080" protocol=TCP localport=8080
netsh advfirewall firewall add rule name="VisionMate Port 8080" dir=in action=allow protocol=TCP localport=8080

echo.
echo ========================================
echo   Firewall Rule Added Successfully!
echo ========================================
echo.
echo Port 8080 is now accessible from mobile devices
echo.
pause
