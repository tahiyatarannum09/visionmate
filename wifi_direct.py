"""
VisionMate - WiFi Direct Mode
Create laptop WiFi hotspot for direct connection
No router needed!
"""
import subprocess
import time

def create_wifi_hotspot(ssid="VisionMate_Spectacles", password="Vision2024"):
    """Create WiFi hotspot on Windows laptop."""
    
    print("=" * 60)
    print("  Creating WiFi Direct Hotspot...")
    print("=" * 60)
    
    try:
        # Stop any existing hosted network
        subprocess.run(["netsh", "wlan", "stop", "hostednetwork"], 
                      capture_output=True, text=True)
        
        # Set up hosted network with SSID and password
        result1 = subprocess.run(
            ["netsh", "wlan", "set", "hostednetwork", 
             f"mode=allow", f"ssid={ssid}", f"key={password}"],
            capture_output=True, text=True
        )
        
        if "hosted network mode" in result1.stdout.lower():
            print(f"[OK] Hotspot configured")
            print(f"     SSID: {ssid}")
            print(f"     Password: {password}")
        else:
            print("[ERROR] Failed to configure hotspot")
            print(result1.stdout)
            return False
        
        # Start the hosted network
        time.sleep(1)
        result2 = subprocess.run(
            ["netsh", "wlan", "start", "hostednetwork"],
            capture_output=True, text=True
        )
        
        if "started" in result2.stdout.lower():
            print(f"[OK] WiFi hotspot started successfully!")
            print()
            print("=" * 60)
            print("  MOBILE SETUP INSTRUCTIONS:")
            print("=" * 60)
            print()
            print(f"  1. On mobile phone:")
            print(f"     Settings > WiFi")
            print()
            print(f"  2. Connect to WiFi network:")
            print(f"     Name: {ssid}")
            print(f"     Password: {password}")
            print()
            print(f"  3. Open browser and go to:")
            print(f"     http://192.168.137.1:5002/viewer?code=XXXXXX")
            print()
            print("  (You'll get the code when spectacles server starts)")
            print()
            print("=" * 60)
            return True
        else:
            print("[ERROR] Failed to start hotspot")
            print(result2.stdout)
            return False
            
    except Exception as e:
        print(f"[ERROR] Hotspot creation failed: {e}")
        return False


def stop_wifi_hotspot():
    """Stop the WiFi hotspot."""
    try:
        subprocess.run(["netsh", "wlan", "stop", "hostednetwork"],
                      capture_output=True, text=True)
        print("[OK] WiFi hotspot stopped")
    except Exception as e:
        print(f"[ERROR] Failed to stop hotspot: {e}")


def get_hotspot_status():
    """Check if hotspot is running."""
    try:
        result = subprocess.run(
            ["netsh", "wlan", "show", "hostednetwork"],
            capture_output=True, text=True
        )
        
        if "started" in result.stdout.lower():
            return True
        return False
    except:
        return False


if __name__ == "__main__":
    print()
    print("Testing WiFi Direct Hotspot Creation...")
    print()
    
    if create_wifi_hotspot():
        print()
        print("[SUCCESS] Hotspot is running!")
        print()
        input("Press Enter to stop hotspot...")
        stop_wifi_hotspot()
    else:
        print()
        print("[FAILED] Could not create hotspot")
        print()
        print("Make sure:")
        print("1. You're running as Administrator")
        print("2. WiFi adapter supports hosted network")
        print("3. WiFi is enabled")
