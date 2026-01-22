import socket
import os
import subprocess

def get_all_ips():
    ips = []
    # Method 1: socket.gethostbyname_ex
    try:
        hostname = socket.gethostname()
        for ip in socket.gethostbyname_ex(hostname)[2]:
            ips.append(ip)
    except:
        pass
    
    # Method 2: Connection to public DNS (most reliable for primary interface)
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0)
        s.connect(('8.8.8.8', 80))
        ips.append(s.getsockname()[0])
        s.close()
    except:
        pass
        
    return list(set(ips))

print("="*40)
print("VISIONMATE NETWORK DIAGNOSTICS")
print("="*40)
print(f"Hostname: {socket.gethostname()}")
print("Possible IP Addresses:")
for ip in get_all_ips():
    print(f" -> {ip}")

print("\nFirewall Status Check (Port 5002):")
try:
    output = subprocess.check_output(['netsh', 'advfirewall', 'firewall', 'show', 'rule', 'name=all'], shell=True).decode()
    if 'VisionMate' in output or '5002' in output:
        print("[OK] VisionMate firewall rule found.")
    else:
        print("[WARN] No VisionMate firewall rule found.")
except:
    print("[ERROR] Could not check firewall.")

print("\nPort 5002 Status:")
try:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1)
    result = s.connect_ex(('127.0.0.1', 5002))
    if result == 0:
        print("[OK] Port 5002 is OPEN and LISTENING.")
    else:
        print("[ERROR] Port 5002 is CLOSED.")
    s.close()
except:
    print("[ERROR] Could not test port.")

print("\nNetwork Connectivity Guide:")
print("1. If phone is on mobile hotspot: Use 192.168.137.1")
print("2. If phone is on Home Wi-Fi: Use 192.168.0.3")
print("3. Ensure phone is NOT on a VPN.")
print("="*40)
