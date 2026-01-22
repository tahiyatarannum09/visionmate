@echo off
set "IFACE=Wi-Fi"
set "IP1=192.168.0.3"
set "MASK1=255.255.255.0"
set "GW=192.168.0.1"
set "IP2=10.218.158.197"
set "MASK2=255.255.0.0"

echo [1/3] Setting Primary Static IP (%IP1%)...
netsh interface ipv4 set address name="%IFACE%" static %IP1% %MASK1% %GW%

echo [2/3] Adding Secondary Legacy IP (%IP2%)...
netsh interface ipv4 add address name="%IFACE%" %IP2% %MASK2%

echo [3/3] Setting DNS...
netsh interface ipv4 set dns name="%IFACE%" static 8.8.8.8
netsh interface ipv4 add dns name="%IFACE%" 8.8.4.4 index=2

echo.
echo ===================================================
echo   NETWORK DUAL-HOMING ENABLED
echo   Laptop now responds to:
echo   1. %IP1% (Local Wi-Fi)
echo   2. %IP2% (Legacy App IP)
echo ===================================================
pause
