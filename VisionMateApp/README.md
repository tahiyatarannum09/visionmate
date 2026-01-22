# VisionMate React Native App

**Privacy-First Camera Streaming for Visually Impaired Users**

A React Native mobile application that connects to VisionMate server to stream camera feed from smart spectacles, with huge accessibility controls and privacy features.

---

## 🎯 Features

### For Blind Users (Wearing Spectacles)
- **HUGE Privacy Button** - 120px tall, full-width, easy to tap
- **Triple-Tap Gesture** - Tap anywhere 3 times to activate privacy
- **Audio Feedback** - TTS announces all actions clearly
- **Auto Privacy** - Camera stops when app is minimized

### Security & Privacy
- ✅ **Pairing Code** - 6-digit code required to connect
- ✅ **Single Device Lock** - Only one viewer allowed
- ✅ **Privacy Mode** - Instant camera stop with one tap
- ✅ **Local Network** - No internet required

---

## 📱 Installation

### Prerequisites
- Node.js 18+ installed
- Android Studio (for Android development)
- React Native CLI installed globally

### Step 1: Install Dependencies
```bash
cd VisionMateApp
npm install
```

### Step 2: Install React Native CLI (if not installed)
```bash
npm install -g react-native-cli
```

### Step 3: For Android
```bash
# Start Metro bundler
npm start

# In another terminal, run Android app
npm run android
```

### Step 4: For iOS (Mac only)
```bash
cd ios
pod install
cd ..
npm run ios
```

---

## 🚀 Quick Start

### 1. Start VisionMate Server (on Laptop)
```bash
cd .. 
python visionmate_server.py
```

Note the:
- **Local IP** (e.g., `192.168.0.3`)
- **6-digit pairing code** (shown on laptop screen)

### 2. Open VisionMate App on Mobile
1. Launch the VisionMate app
2. Enter the **Server IP** (from Step 1)
3. Enter the **6-digit pairing code**
4. Tap **CONNECT**

### 3. Start Streaming
- Camera feed appears automatically
- Use the **HUGE RED BUTTON** to stop camera (privacy mode)
- Triple-tap anywhere on screen for emergency privacy stop

---

## 📂 Project Structure

```
VisionMateApp/
├── App.tsx                 # Main app component
├── package.json            # Dependencies
├── index.js                # Entry point
├── android/                # Android-specific code
│   └── app/
│       └── build.gradle   # Android config
├── ios/                    # iOS-specific code (if needed)
└── README.md              # This file
```

---

## 🎨 Key Components

### Pairing Screen
- Input for server IP address
- 6-digit code entry with large text
- Connect button with visual feedback

### Streaming Screen
- Full-screen camera view
- Status indicators (connection, FPS, latency)
- **HUGE privacy button** (120px tall)
- Stats overlay showing performance

### Privacy Features
- Instant camera stop
- Visual + audio feedback
- Triple-tap gesture support
- Auto-stop on app minimize

---

## 🔧 Troubleshooting

### Cannot Connect to Server
1. Ensure mobile and laptop are on **same WiFi network**
2. Check server IP is correct (shown on laptop)
3. Verify pairing code matches exactly
4. Check Windows Firewall allows port 5002

### No Audio Feedback (TTS)
- Grant microphone/speech permissions in Android settings
- Restart the app

### Camera Not Showing
- Check privacy mode is OFF (button should say "STOP CAMERA")
- Tap privacy button to toggle
- Verify server is streaming (check laptop console)

---

## 📝 Configuration

### Change Default Server IP
Edit `App.tsx`:
```typescript
const [serverIP, setServerIP] = useState('192.168.0.3'); // Change this
```

### Adjust Privacy Button Size
Edit `styles.privacyButton` in `App.tsx`:
```typescript
privacyButton: {
  height: 120,  // Adjust this value
  // ...
}
```

---

## 🔒 Security Notes

- All connections stay on **local network only**
- **Pairing code** changes on each server restart
- **Single device lock** prevents unauthorized viewers
- **Privacy mode** stops camera instantly
- No data sent to cloud or internet

---

## 🎯 Accessibility Features

- **48px minimum touch targets** (WCAG compliant)
- **High contrast UI** (white on black)
- **Large text sizes** (24px+ for labels)
- **Audio feedback** for all actions
- **Triple-tap gesture** for emergency stop
- **Screen reader friendly** (accessibility labels)

---

## 📦 Building APK

### Debug APK
```bash
cd android
./gradlew assembleDebug
```
APK location: `android/app/build/outputs/apk/debug/app-debug.apk`

### Release APK
```bash
cd android
./gradlew assembleRelease
```
APK location: `android/app/build/outputs/apk/release/app-release.apk`

---

## 🤝 Support

For issues or questions:
1. Check server is running (`python visionmate_server.py`)
2. Verify WiFi connection
3. Review troubleshooting section above

---

## 📄 License

MIT License - Built for accessibility and privacy

---

**Made with ❤️ for visually impaired users**
