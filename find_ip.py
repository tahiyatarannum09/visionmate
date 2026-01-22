import socket
import subprocess

print("=" * 60)
print("  FINDING YOUR WIFI IP ADDRESS")
print("=" * 60)
print()

# Method 1: Get hostname IP
hostname = socket.gethostname()
local_ip = socket.gethostbyname(hostname)
print(f"Method 1 - Hostname IP: {local_ip}")

# Method 2: Connect to external address to find real IP
try:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    wifi_ip = s.getsockname()[0]
    s.close()
    print(f"Method 2 - WiFi IP (BEST): {wifi_ip}")
    print()
    print("=" * 60)
    print("  USE THIS IP FOR YOUR MOBILE:")
    print(f"  http://{wifi_ip}:5000/viewer")
    print("=" * 60)
except Exception as e:
    print(f"Could not detect WiFi IP: {e}")

print()
print("All network interfaces:")
print("-" * 60)

# Show all IPs
result = subprocess.run(['ipconfig'], capture_output=True, text=True)
lines = result.stdout.split('\n')
current_adapter = ""
for line in lines:
    if "adapter" in line.lower():
        current_adapter = line.strip()
        print(f"\n{current_adapter}")
    elif "IPv4" in line:
        ip = line.split(":")[-1].strip()
        print(f"  IP: {ip}")
        
print()
print("=" * 60)
