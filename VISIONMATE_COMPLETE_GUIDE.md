# VisionMate - Complete System Guide

**Privacy-First Smart Spectacles for Visually Impaired Users**

System connecting laptop camera (as spectacles) to React Native mobile app with huge privacy controls.

---

## 📁 What You Have

```
OrbitShare_v2_20260113_1401/
│
├── visionmate_server.py          # Main server (runs on laptop)
├── encryption.py                  # Security module
├── templates/
│   ├── visionmate_camera.html    # Laptop camera interface
│   ├── visionmate_viewer.html    # Web viewer (backup)
│   └── visionmate_error.html     # Error pages
│
├── VisionMateApp/                 # 📱 REACT NATIVE MOBILE APP
│   ├── App.tsx                    # Main app code
│   ├── package.json               # Dependencies
│   ├── README.md                  # App documentation
│   └── android/                   # Android build files
│
├── START_VISIONMATE.bat           # Quick start server
└── SETUP_REACT_NATIVE_APP.bat     # Setup mobile app
```

---

## 🚀 Complete Setup (First Time)

### PART 1: Setup React Native App (ONE TIME)

1. **Run the setup script:**
   ```
   Double-click: SETUP_REACT_NATIVE_APP.bat
   ```
   This installs all dependencies (takes 5-10 minutes)

2. **Install Android Studio** (if not installed):
   - Download from: https://developer.android.com/studio
   - Install with default settings
   - Open Android Studio > Configure > SDK Manager
   - Install Android SDK Platform 33+

3. **Enable Developer Mode on Android Phone:**
   - Settings > About Phone
   - Tap "Build Number" 7 times
   - Go back > Developer Options
   - Enable "USB Debugging"

---

### PART 2: Running the System

#### Step 1: Start Server (Laptop)
```
Double-click: START_VISIONMATE.bat
```

You'll see:
```
Local IP: 192.168.0.3
6-Digit Code: 123456
```

#### Step 2: Run Mobile App

**Option A: USB Connected**
```bash
cd VisionMateApp
npm run android
```

**Option B: Build APK & Install**
```bash
cd VisionMateApp
cd android
gradlew assembleDebug
```
APK location: `android/app/build/outputs/apk/debug/app-debug.apk`
Transfer to phone and install.

#### Step 3: Connect the App

1. Open VisionMate app on phone
2. Enter **Server IP**: `192.168.0.3` (from Step 1)
3. Enter **Pairing Code**: `123456` (from Step 1)
4. Tap **CONNECT**

#### Step 4: Use the App

- Camera feed appears automatically
- **HUGE RED BUTTON** at bottom = Stop camera (privacy mode)
- **Triple-tap anywhere** = Emergency privacy stop
- **Audio announces** all actions

---

## 🎯 How It Works

### For Blind Person (Wearing Spectacles)

**Laptop = Smart Spectacles Camera**
- Laptop camera acts as spectacles camera
- Shows pairing code on screen
- Camera auto-stops if browser is closed/minimized

### For Viewer (Using Mobile)

**Mobile App = Remote Viewer**
- Sees exactly what spectacles see
- HUGE privacy button (120px tall, full width)
- Triple-tap gesture for emergency stop
- Audio feedback for all actions

---

## 🔒 Privacy & Security Features

### Automatic Protection
✅ Camera stops when laptop minimized/closed  
✅ Camera stops when mobile app minimized  
✅ Only ONE mobile can connect at a time  
✅ New pairing code on each restart  

### Manual Controls
✅ **HUGE privacy button** - tap to stop camera  
✅ **Triple-tap gesture** - emergency stop anywhere  
✅ **Audio feedback** - "Privacy mode activated"  
✅ **Visual indicators** - red/green button states  

### Network Security
✅ **Local network only** - no internet required  
✅ **6-digit pairing codes** - prevents unauthorized access  
✅ **Session-based** - connection ends when app closes  

---

## 📱 Mobile App Features

### Pairing Screen
- Large input for server IP
- 6-digit code entry (32px text)
- Big CONNECT button

### Streaming Screen
- Full-screen camera view
- Status bar (connection, encryption)
- Performance stats (FPS, latency)
- **HUGE privacy button** (can't miss it!)

### Accessibility
- 48px+ minimum touch targets
- High contrast (black background, white text)
- Audio feedback via TTS
- Screen reader compatible
- Triple-tap gesture support

---

## 🔧 Troubleshooting

### "Cannot connect to server"
**Fix:**
1. Ensure laptop and mobile on **same WiFi**
2. Check server IP matches (shown on laptop)
3. Verify pairing code is correct
4. Allow port 5002 in Windows Firewall:
   ```
   netsh advfirewall firewall add rule name="VisionMate" dir=in action=allow protocol=TCP localport=5002
   ```

### "Connection refused"
**Fix:**
1. Restart VisionMate server
2. Get new pairing code
3. Update IP in mobile app

### "No camera feed"
**Fix:**
1. Check privacy mode is OFF (button says "STOP CAMERA")
2. Tap privacy button to toggle
3. Check laptop camera permissions

### "No audio feedback"
**Fix:**
1. Grant speech permissions in Android settings
2. Restart app
3. Check phone volume is up

---

## 🎨 Customization

### Change Button Size
Edit `VisionMateApp/App.tsx`:
```typescript
privacyButton: {
  height: 150,  // Make bigger (default: 120)
  // ...
}
```

### Change Default IP
Edit `VisionMateApp/App.tsx`:
```typescript
const [serverIP, setServerIP] = useState('YOUR_IP_HERE');
```

### Change Audio Speed
Edit `VisionMateApp/App.tsx`:
```typescript
Tts.setDefaultRate(0.7);  // Faster (default: 0.5)
```

---

## 📦 Building APK for Distribution

### Debug APK (for testing)
```bash
cd VisionMateApp/android
gradlew assembleDebug
```
Location: `app/build/outputs/apk/debug/app-debug.apk`

### Release APK (for production)
```bash
cd VisionMateApp/android
gradlew assembleRelease
```
Location: `app/build/outputs/apk/release/app-release.apk`

---

## 🎯 Use Cases

### Smart Spectacles for Blind Users
- Blind person wears laptop as spectacles (camera forward)
- Helper uses mobile app to see what blind person sees
- Helper can guide: "Turn left, door is ahead"
- Blind person can activate privacy anytime

### Remote Assistance
- Field technician wears laptop
- Expert views remotely via mobile
- Expert guides technician through repairs
- Privacy mode for sensitive areas

### Security & Monitoring
- One camera (laptop) in a room
- One authorized viewer (mobile)
- No cloud storage, all local
- Privacy controls for sensitive moments

---

## 📊 System Specs

**Laptop (Spectacles Camera):**
- Camera: 720p @ 30fps
- Network: WiFi (acts as camera source)
- OS: Windows 10/11

**Mobile (Viewer App):**
- OS: Android 8.0+ (iOS support possible)
- Network: Same WiFi as laptop
- Screen: Any size (responsive UI)

**Performance:**
- Latency: ~100-200ms
- Frame Rate: 25-30 FPS
- Quality: HD (adjustable)

---

## 🆘 Quick Reference

| Action | How To |
|--------|--------|
| Start server | `START_VISIONMATE.bat` |
| Setup app | `SETUP_REACT_NATIVE_APP.bat` |
| Run app | `cd VisionMateApp && npm run android` |
| Stop camera | Tap HUGE red button |
| Emergency stop | Triple-tap anywhere |
| New connection | Restart server, get new code |
| Check connection | Look at status dot (green = connected) |

---

## 📞 Support

**Server Running?**
- Check terminal shows "Running on http://..."
- Note the Local IP and pairing code

**Mobile Connected to WiFi?**
- Settings > WiFi
- Must be same network as laptop

**App Installed?**
- USB: `npm run android`
- APK: Build and transfer to phone

---

**Made with ❤️ for accessibility and privacy**
