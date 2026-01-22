@echo off
echo ============================================================
echo   WINDOWS FIREWALL - ALLOW PORT 5000
echo ============================================================
echo.
echo This will allow incoming connections on port 5000
echo so your mobile can connect to the Smart Spectacles server.
echo.
echo Press any key to add firewall rule...
pause >nul

netsh advfirewall firewall add rule name="Smart Spectacles Server" dir=in action=allow protocol=TCP localport=5000

echo.
echo ============================================================
echo   FIREWALL RULE ADDED!
echo ============================================================
echo.
echo Your mobile should now be able to connect.
echo.
echo Press any key to close...
pause >nul
