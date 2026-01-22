# 🍓 VisionMate - Raspberry Pi Setup Guide

**Complete guide for running VisionMate on Raspberry Pi with camera hardware**

---

## 📋 **Hardware Requirements**

### **Minimum Setup:**
- Raspberry Pi 3B+ / 4 / 5
- Pi Camera Module (v1, v2, or v3) **OR** USB Webcam
- MicroSD Card (16GB+)
- Power supply (5V 3A recommended)
- WiFi connection

### **Recommended Setup:**
- Raspberry Pi 4 (4GB RAM)
- Pi Camera Module v3
- 32GB MicroSD Card (Class 10)
- Official Raspberry Pi Power Supply
- Case with camera mount
- Optional: Battery pack for portability

---

## 🚀 **Quick Setup (5 minutes)**

### **Step 1: Install Raspberry Pi OS**

Download and flash Raspberry Pi OS (64-bit recommended):
```bash
# Using Raspberry Pi Imager
# Select: Raspberry Pi OS (64-bit)
# Enable SSH and WiFi in settings
```

### **Step 2: Enable Camera**

```bash
# Open config
sudo raspi-config

# Navigate to: Interface Options → Camera → Enable
# Reboot when prompted
sudo reboot
```

### **Step 3: Install Dependencies**

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python packages
sudo apt install -y python3-pip python3-opencv python3-flask espeak

# Install Pi Camera library (for Pi Camera Module)
sudo apt install -y python3-picamera2

# Install VisionMate dependencies
pip3 install flask flask-socketio cryptography
```

### **Step 4: Copy VisionMate Files**

```bash
# Clone from GitHub (when available)
git clone https://github.com/yourusername/visionmate.git
cd visionmate

# OR copy files via SCP
scp -r VisionMate/ pi@YOUR_PI_IP:~/
```

### **Step 5: Run VisionMate**

```bash
# Run the Raspberry Pi compatible server
python3 visionmate_raspberry.py

# OR run the main server (auto-detects camera)
python3 visionmate_server.py
```

---

## 📷 **Camera Configuration**

### **Option 1: Pi Camera Module (Recommended)**

```bash
# Test Pi Camera
libcamera-still -o test.jpg

# If working, VisionMate will auto-detect it
```

**Supported Pi Cameras:**
- ✅ Pi Camera v1 (5MP)
- ✅ Pi Camera v2 (8MP)
- ✅ Pi Camera v3 (12MP, autofocus)
- ✅ Pi Camera HQ (12.3MP)
- ✅ Pi NoIR Camera (for low light)

### **Option 2: USB Webcam**

```bash
# Check if USB camera is detected
ls /dev/video*

# Test with OpenCV
python3 -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Camera FAIL')"
```

**Supported USB Cameras:**
- ✅ Logitech C920/C922/C930e
- ✅ Microsoft LifeCam
- ✅ Any UVC-compatible webcam
- ✅ Most generic USB webcams

---

## 🔧 **Raspberry Pi Specific Files**

### **Main Server (Pi Compatible):**
```
visionmate_raspberry.py  - Auto-detects Pi Camera or USB
```

### **Requirements for Pi:**
```
# requirements_pi.txt
flask
flask-socketio
opencv-python
picamera2  # For Pi Camera
```

---

## 🌐 **Network Setup**

### **Find Pi's IP Address:**
```bash
hostname -I
# OR
ip addr show wlan0 | grep inet
```

### **Connect from Mobile:**
```
http://PI_IP_ADDRESS:5002/mobile
```

### **Auto-Start on Boot:**

```bash
# Create systemd service
sudo nano /etc/systemd/system/visionmate.service
```

**Paste this content:**
```ini
[Unit]
Description=VisionMate Camera Server
After=network.target

[Service]
ExecStart=/usr/bin/python3 /home/pi/visionmate/visionmate_raspberry.py
WorkingDirectory=/home/pi/visionmate
Restart=always
User=pi

[Install]
WantedBy=multi-user.target
```

**Enable auto-start:**
```bash
sudo systemctl enable visionmate
sudo systemctl start visionmate
```

---

## 🔊 **Audio Setup (Text-to-Speech)**

### **Install espeak:**
```bash
sudo apt install espeak -y

# Test
espeak "Hello, VisionMate is ready"
```

### **For Better Quality (Optional):**
```bash
# Install Festival TTS
sudo apt install festival -y
echo "Hello VisionMate" | festival --tts
```

---

## 🔒 **Privacy Controls**

### **Hardware Button (Optional):**

Connect a button to GPIO for physical privacy control:

```python
# Add to visionmate_raspberry.py
import RPi.GPIO as GPIO

PRIVACY_BUTTON = 17  # GPIO pin

GPIO.setmode(GPIO.BCM)
GPIO.setup(PRIVACY_BUTTON, GPIO.IN, pull_up_down=GPIO.PUD_UP)

def button_callback(channel):
    session.toggle_privacy()

GPIO.add_event_detect(PRIVACY_BUTTON, GPIO.FALLING, 
                     callback=button_callback, bouncetime=300)
```

---

## 📊 **Performance Optimization**

### **For Best Performance:**

```bash
# Increase GPU memory
sudo raspi-config
# → Performance Options → GPU Memory → 256

# Disable unused services
sudo systemctl disable bluetooth
sudo systemctl disable hciuart
```

### **Expected Performance:**
| Pi Model | Resolution | FPS | Latency |
|----------|-----------|-----|---------|
| Pi 3B+ | 640x480 | 20-25 | 150-250ms |
| Pi 4 (2GB) | 720p | 25-30 | 100-200ms |
| Pi 4 (4GB) | 720p | 30 | 80-150ms |
| Pi 5 | 1080p | 30 | 50-100ms |

---

## 🔌 **Wiring Diagram (Pi Camera)**

```
Raspberry Pi
┌─────────────────┐
│                 │
│  [Camera Port]◄─┼─── Pi Camera Ribbon Cable
│                 │
│  [USB]          │◄── Optional: USB Webcam
│                 │
│  [GPIO 17]      │◄── Optional: Privacy Button
│  [GPIO GND]     │◄── Button Ground
│                 │
│  [Power]        │◄── 5V Power Supply
└─────────────────┘
```

---

## 🐛 **Troubleshooting**

### **Camera Not Detected:**
```bash
# Check if camera interface is enabled
vcgencmd get_camera
# Should show: supported=1 detected=1

# For Pi Camera v3 / newer kernel:
sudo nano /boot/config.txt
# Add: dtoverlay=imx708
sudo reboot
```

### **Low Frame Rate:**
```bash
# Reduce resolution in code
# Edit visionmate_raspberry.py:
# Change (640, 480) to (320, 240)
```

### **Audio Not Working:**
```bash
# Check audio output
aplay -l

# Set audio output
sudo raspi-config
# → System Options → Audio → Choose output
```

### **Can't Connect from Mobile:**
```bash
# Check firewall
sudo ufw allow 5002/tcp

# Check if server is running
curl http://localhost:5002/status
```

---

## 📱 **Mobile Connection**

### **On Same WiFi:**
1. Find Pi's IP: `hostname -I`
2. On mobile browser: `http://PI_IP:5002/mobile`
3. Enter 6-digit pairing code
4. View live stream!

### **Create Hotspot (No Router):**
```bash
# Pi creates its own WiFi network
sudo apt install hostapd dnsmasq -y
# Configure as access point
# Mobile connects directly to Pi's WiFi
```

---

## 🎒 **Portable Setup**

### **Bill of Materials:**
- Raspberry Pi 4 (~$55)
- Pi Camera v3 (~$25)
- Battery pack 10000mAh (~$20)
- 3D printed glasses frame (~$10)
- MicroSD 32GB (~$10)

**Total: ~$120**

### **Battery Life:**
- 10000mAh battery → ~4-5 hours
- 20000mAh battery → ~8-10 hours

---

## ✅ **Quick Test Checklist**

- [ ] Raspberry Pi boots normally
- [ ] Camera interface is enabled
- [ ] Camera is detected (`vcgencmd get_camera`)
- [ ] Python dependencies installed
- [ ] VisionMate server starts without errors
- [ ] Pairing code is announced (audio)
- [ ] Mobile can reach `http://PI_IP:5002`
- [ ] Pairing code connects successfully
- [ ] Video stream is visible on mobile
- [ ] Privacy mode works (spoken feedback)

---

## 🔗 **Useful Commands**

```bash
# Start VisionMate
python3 visionmate_raspberry.py

# Check status
curl http://localhost:5002/status

# View logs
journalctl -u visionmate -f

# Restart service
sudo systemctl restart visionmate

# Stop service
sudo systemctl stop visionmate

# Check camera
libcamera-hello --list-cameras
```

---

## 🌟 **Advanced: 3D Printed Glasses**

For a complete wearable solution, you can 3D print a glasses frame that holds:
- Raspberry Pi Zero 2 W
- Pi Camera v3 (miniature)
- Small battery pack

**STL files available:** Search "Raspberry Pi camera glasses" on Thingiverse

---

## 📞 **Support**

### **Common Issues:**
1. **No camera:** Enable camera interface in raspi-config
2. **No audio:** Install espeak: `sudo apt install espeak`
3. **Slow stream:** Reduce resolution or use Pi 4
4. **Can't connect:** Check WiFi and firewall

### **Getting Help:**
- Check GitHub Issues
- Review logs: `journalctl -u visionmate`
- Test camera: `libcamera-hello`

---

## 🎉 **Success!**

Once everything is working, you have a fully portable VisionMate system:
- Raspberry Pi in a small case or bag
- Camera pointing forward
- Mobile phone for helper view
- Complete privacy control for blind user

**You're ready to help blind people navigate independently!** 🦯✨

---

*Made with ❤️ for accessibility*
