# 🚀 VisionMate - Quick Setup Guide

**Get started in 5 minutes!**

---

## ⚡ **Super Quick Start**

```bash
# 1. Install Python dependencies
pip install flask flask-socketio cryptography opencv-python pyttsx3 keyboard

# 2. Start the server
python visionmate_server.py

# 3. On mobile browser, open:
http://YOUR_LAPTOP_IP:5002/mobile

# 4. Done! 🎉
```

---

## 📋 **Step-by-Step Installation**

### **1. Check Python Installation**

Open Command Prompt and run:
```bash
python --version
```

You should see: `Python 3.8` or higher

**Don't have Python?** Download from: https://www.python.org/downloads/

---

### **2. Install Required Packages**

Navigate to the project folder:
```bash
cd c:\Users\HP\Desktop\OrbitShare_v2_20260113_1401
```

Install dependencies:
```bash
pip install -r requirements.txt
```

**Or install manually:**
```bash
pip install flask flask-socketio cryptography opencv-python pyttsx3 keyboard gunicorn psycopg2-binary pyopenssl
```

---

### **3. Configure Windows Firewall**

**Right-click and "Run as Administrator":**
```
FIX_FIREWALL.bat
```

This allows Python to accept network connections.

---

### **4. Start VisionMate Server**

**Option A: Double-click the startup script**
```
START_VISIONMATE_FINAL.bat
```

**Option B: Run from Command Prompt**
```bash
python visionmate_server.py
```

You should see:
```
===========================================================
  VisionMate - Privacy-First Camera Streaming
===========================================================

  Local IP: 192.168.1.100
  
  STEP 1: Open this URL on laptop:
          http://localhost:5002
  
  Pairing Code: 496447
  
  STEP 3: On mobile, go to:
          http://192.168.1.100:5002/viewer?code=496447
===========================================================
```

The pairing code will also be **spoken aloud**!

---

### **5. Connect from Mobile**

**Make sure mobile is on SAME WiFi as laptop!**

**Option A: Use mobile landing page (Recommended)**
```
http://YOUR_LAPTOP_IP:5002/mobile
```
- Shows nearby devices
- Enter pairing code
- Beautiful interface

**Option B: Direct viewer URL**
```
http://YOUR_LAPTOP_IP:5002/viewer?code=496447
```
- Replace `YOUR_LAPTOP_IP` with your laptop's IP address
- Replace `496447` with the actual pairing code

---

## 🎮 **Test Privacy Controls**

Once connected, test the keyboard controls on the laptop:

| Press | Result |
|-------|--------|
| `P` | Toggle privacy mode (camera stops/starts) |
| `ESC` | Emergency stop (immediate camera off) |
| `S` | Status announcement (spoken aloud) |

---

## 🔍 **Finding Your Laptop IP Address**

**Windows:**
```bash
ipconfig
```
Look for "IPv4 Address" under your WiFi adapter (e.g., `192.168.1.100`)

**Or use the built-in tool:**
```bash
python find_ip.py
```

---

## ❓ **Troubleshooting**

### **Problem: "pip not found"**

**Solution:** Add Python to PATH:
1. Search "Environment Variables" in Windows
2. Edit "Path" variable
3. Add Python installation folder
4. Restart Command Prompt

### **Problem: "Permission denied" on port 5002**

**Solution:** Run as Administrator or use different port:
```bash
# Edit visionmate_server.py, change last line:
socketio.run(app, host='0.0.0.0', port=5003)
```

### **Problem: Mobile can't connect**

**Checklist:**
- ✅ Both devices on SAME WiFi network
- ✅ Firewall exception added (run `FIX_FIREWALL.bat`)
- ✅ Correct IP address used
- ✅ Correct pairing code entered
- ✅ Server is running (check Command Prompt)

**Still not working?**
- Disable Windows Firewall temporarily
- Disable antivirus temporarily
- Restart laptop and try again

### **Problem: Camera not detected**

**Solution:**
1. Check camera is not in use by another app
2. Grant camera permissions to Python
3. Test with: `python test_camera.py`
4. Try external USB camera

---

## 📱 **Mobile Browser Tips**

### **Best Browsers:**
- ✅ Chrome (Android) - Best performance
- ✅ Safari (iOS) - Good compatibility
- ✅ Firefox - Works well
- ⚠️ Edge - Some issues with full-screen

### **Full-Screen Mode:**
- Tap the video area
- Look for full-screen icon
- Or use browser's full-screen option

### **Save to Home Screen:**
1. Open in browser
2. Tap menu (3 dots)
3. "Add to Home Screen"
4. Launches like an app!

---

## 🎯 **Quick Test Checklist**

Run through this checklist to verify everything works:

- [ ] Python installed (version 3.8+)
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Firewall exception added
- [ ] Server starts without errors
- [ ] Pairing code displayed and spoken
- [ ] Laptop dashboard opens (`http://localhost:5002`)
- [ ] Mobile can access server (same WiFi)
- [ ] Pairing code connects successfully
- [ ] Video stream visible on mobile
- [ ] Privacy controls work (P, ESC, S keys)
- [ ] Audio announcements working

**All checked?** You're ready to go! 🎉

---

## 🌟 **Next Steps**

### **Daily Use:**
1. Start server (`START_VISIONMATE_FINAL.bat`)
2. Note pairing code (spoken aloud)
3. Mobile connects with code
4. Put laptop in backpack
5. Helper guides blind user!

### **Optional Enhancements:**
- Build React Native app (`VisionMateApp/`)
- Deploy cloud server (`CLOUD_DEPLOYMENT.md`)
- Set up auto-start on boot
- Configure voice commands

### **Learn More:**
- Read `FOR_BLIND_USERS.md` for user guide
- Read `PRODUCTION_GUIDE.md` for advanced setup
- Read `SHARE_PACKAGE_README.md` for complete documentation

---

## 💡 **Pro Tips**

### **For Server (Laptop):**
- Use wireless keyboard for easier privacy controls
- Keep laptop plugged into power bank
- Position in backpack with camera facing forward
- Test audio announcements before leaving

### **For Mobile (Helper):**
- Use headphones to hear audio better
- Keep phone charged (battery drain from streaming)
- Use WiFi instead of mobile data (faster)
- Respect privacy mode (don't ask to resume)

### **For Best Performance:**
- Use 5GHz WiFi instead of 2.4GHz
- Stay within 30-50 meters (WiFi range)
- Close background apps on both devices
- Use good lighting for better video quality

---

## 📞 **Need Help?**

### **Common Issues:**

**"ModuleNotFoundError: No module named 'cv2'"**
```bash
pip install opencv-python
```

**"Address already in use: 5002"**
```bash
# Another program is using port 5002
# Kill the process or use different port
```

**"Camera index 0 not found"**
```bash
# Try different camera index in visionmate_server.py
# Change: cv2.VideoCapture(0) to cv2.VideoCapture(1)
```

### **Still Stuck?**

1. Check `README.md` troubleshooting section
2. Review error messages carefully
3. Search for error online
4. Ask in GitHub issues

---

## ✅ **Success!**

If you can see the video stream on your mobile device, **congratulations!** 🎉

You now have a working VisionMate system that can help blind people navigate independently!

---

**Total Setup Time:** 5-15 minutes  
**Ready to Help Blind Users!** 🦯✨

---

*Made with ❤️ for blind people everywhere*
