# 🦯 VisionMate - Smart Spectacles for Blind Users

<div align="center">

![VisionMate Logo](https://img.shields.io/badge/VisionMate-v1.0-blue?style=for-the-badge)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.8+-yellow?style=for-the-badge&logo=python)](https://www.python.org/)
[![Status](https://img.shields.io/badge/Status-Production%20Ready-success?style=for-the-badge)](https://github.com)

**Privacy-First Camera Streaming System for Visual Assistance**

*Empowering blind individuals to navigate the world independently*

[Features](#-features) • [Quick Start](#-quick-start) • [Build Guide](#-building-mobile-app) • [Raspberry Pi](#-raspberry-pi-support)

</div>

---

## 📖 What is VisionMate?

VisionMate is a revolutionary assistive technology that empowers **blind individuals to navigate independently**. A helper views the camera feed from spectacles (laptop or Raspberry Pi in backpack) on their mobile device, while the **blind person retains complete privacy control** via keyboard shortcuts.

### 🎯 Core Philosophy

> *"The blind person controls everything. The helper just views."*

### 💡 The Problem We Solve

- **253 million** people are visually impaired worldwide
- Commercial solutions cost **$2,000-$4,000**
- Existing services charge **$89-$329/month**
- Most blind people can't afford assistive technology

### ✨ Our Solution

- **Only ~$50-120** to get started (with Raspberry Pi)
- **$0/month** to operate (local mode)
- **2 minutes** daily setup
- **Complete privacy** control for blind users
- **Works on any platform** - Windows, Mac, Linux, Raspberry Pi

---

## 🌟 Key Features

### For Blind Users
- ⌨️ **Keyboard Privacy Controls** - `P` to toggle, `ESC` for emergency stop, `S` for status
- 🔊 **Audio Announcements** - Everything spoken out loud for accessibility
- 🎒 **Portable Design** - Laptop or Raspberry Pi in backpack
- 🔋 **Long Battery Life** - 4-10 hours with power bank
- 🚫 **No UI Required** - Completely headless operation

### For Helpers
- 📱 **Mobile Viewing** - Native app or browser-based
- 👁️ **Read-Only Access** - Cannot control camera (respects privacy)
- 🌐 **Works Anywhere** - Local WiFi or global internet
- 📊 **Performance Stats** - Real-time FPS and latency monitoring

### Privacy & Security
- 🔒 **End-to-End Encryption** (AES-256-GCM)
- 🔑 **6-Digit Pairing Codes** - Secure session authentication
- 👤 **Single Device Lock** - Only ONE helper at a time
- 🎛️ **Complete Control** - Blind person has all privacy controls
- 🚫 **No Recording** - Privacy mode stops everything instantly

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Webcam (built-in, USB, or Pi Camera)
- WiFi connection

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/visionmate.git
cd visionmate

# Install Python dependencies
pip install -r requirements.txt

# Start the server
python visionmate_server.py
```

### Connect Mobile Device

**On Laptop/Raspberry Pi (Spectacles):**
```
Server starts at: http://localhost:5002
Pairing code is spoken aloud and displayed
```

**On Mobile (Helper):**
```
1. Connect to same WiFi network
2. Open browser: http://SPECTACLES_IP:5002/mobile
3. Enter 6-digit pairing code
4. View live stream!
```

### Privacy Controls

| Key | Action | Audio Announcement |
|-----|--------|-------------------|
| **P** | Toggle Privacy | "Privacy ON/OFF. Camera stopped/started." |
| **ESC** | Emergency Stop | "Emergency stop activated. Camera off." |
| **S** | Status Check | "Status: Helper connected. Camera active." |

---

## 📱 Building Mobile App

### Option 1: Browser (Recommended - No Build Required)

The mobile interface works perfectly in any mobile browser:
```
http://SPECTACLES_IP:5002/mobile
```

**No installation needed!** Just open the URL and connect.

### Option 2: Native Mobile App (React Native)

For a native app experience, build from source:

#### **Windows:**
```batch
# Run the automated build script
setup_mobile_app.bat
```

#### **Mac/Linux:**
```bash
# Run the automated build script
chmod +x setup_mobile_app.sh
./setup_mobile_app.sh
```

#### **Manual Build:**

```bash
# Navigate to app directory
cd VisionMateApp

# Install dependencies
npm install

# For Android
npm run android

# For iOS (Mac only)
cd ios && pod install && cd ..
npm run ios
```

### Build Requirements

**Android:**
- Node.js 16+
- JDK 11 or higher
- Android SDK (installed via Android Studio)
- USB debugging enabled on device (or emulator running)

**iOS (Mac only):**
- Node.js 16+
- Xcode 12+
- CocoaPods
- iOS device or simulator

### Build Outputs

**Android APK:**
```
VisionMateApp/android/app/build/outputs/apk/release/app-release.apk
```

**iOS IPA:**
```
VisionMateApp/ios/build/VisionMateApp.xcarchive
```

---

## 🍓 Raspberry Pi Support

VisionMate works perfectly on Raspberry Pi with camera hardware!

### Quick Raspberry Pi Setup

```bash
# Install system dependencies
sudo apt update
sudo apt install -y python3-pip python3-opencv espeak

# Install Pi Camera support (for Pi Camera Module)
sudo apt install -y python3-picamera2

# Install VisionMate
git clone https://github.com/yourusername/visionmate.git
cd visionmate
pip3 install -r requirements.txt

# Run on Raspberry Pi
python3 visionmate_raspberry.py
```

### Supported Hardware
- ✅ Raspberry Pi 3B+ / 4 / 5
- ✅ Pi Camera Module (v1, v2, v3)
- ✅ USB Webcams
- ✅ Any UVC-compatible camera

### Complete Pi Guide
See [RASPBERRY_PI_GUIDE.md](RASPBERRY_PI_GUIDE.md) for:
- Hardware setup
- Camera configuration
- Auto-start on boot
- Performance optimization
- Wiring diagrams

---

## 📁 Project Structure

```
VisionMate/
├── 📄 visionmate_server.py          # Main server (Windows/Mac/Linux)
├── 📄 visionmate_raspberry.py       # Raspberry Pi optimized server
├── 📄 spectacle_webrtc.py          # Alternative WebRTC server
├── 🔐 encryption.py                 # E2E encryption module
│
├── 📁 templates/                    # Web interfaces
│   ├── visionmate_camera.html       # Spectacles dashboard
│   ├── visionmate_viewer.html       # Mobile viewer (full-screen)
│   └── visionmate_mobile.html       # Mobile landing page
│
├── 📁 VisionMateApp/               # React Native mobile app (source only)
│   ├── App.tsx                      # Main app component
│   ├── package.json                 # Dependencies list
│   └── android/                     # Android config (no build files)
│       └── app/
│           └── build.gradle         # Build configuration
│
├── 📄 requirements.txt              # Python dependencies
├── 🚀 setup_mobile_app.bat         # Windows mobile app builder
├── 🚀 setup_mobile_app.sh          # Unix mobile app builder
│
└── 📚 Documentation/
    ├── README.md                    # This file
    ├── QUICK_SETUP.md              # 5-minute setup guide
    ├── RASPBERRY_PI_GUIDE.md       # Hardware setup guide
    ├── PRODUCTION_GUIDE.md         # Advanced deployment
    └── FOR_BLIND_USERS.md          # User manual
```

**Note:** Build artifacts (node_modules, .gradle, build/, APKs, IPAs) are **not included** in the repository. Use the setup scripts to build.

---

## 🎯 Two Operating Modes

### Local Mode (WiFi/Hotspot)
**Use when:** Helper and blind person are together (0-50 meters)

**Advantages:**
- ✅ Faster (100-300ms latency)
- ✅ More private (no cloud)
- ✅ Works offline
- ✅ No internet required

### Cloud Mode (Internet)
**Use when:** Helper and blind person are apart (unlimited distance)

**Advantages:**
- ✅ Unlimited distance
- ✅ Works globally
- ✅ Remote monitoring
- ✅ Still encrypted E2E

See [CLOUD_DEPLOYMENT.md](CLOUD_DEPLOYMENT.md) for deployment guide.

---

## 💻 Technical Stack

**Backend:**
- Python 3.8+ (Flask, Flask-SocketIO)
- OpenCV (camera processing)
- Cryptography (E2E encryption)
- Picamera2 (Raspberry Pi camera support)

**Frontend:**
- HTML5 + CSS3 + JavaScript
- Socket.IO (real-time communication)
- MJPEG/WebRTC streaming
- Glassmorphism design

**Mobile App:**
- React Native
- TypeScript
- Native Android/iOS components

**Security:**
- ECDH (key exchange)
- AES-256-GCM (encryption)
- HKDF (key derivation)
- Automatic key rotation

---

## 📊 Performance

| Platform | Resolution | FPS | Latency |
|----------|-----------|-----|---------|
| Windows/Mac | 720p HD | 25-30 | 100-300ms |
| Raspberry Pi 4 | 720p HD | 25-30 | 100-200ms |
| Raspberry Pi 3B+ | 640x480 | 20-25 | 150-250ms |
| Cloud Mode | 720p HD | 20-25 | 200-500ms |

---

## 💰 Cost Breakdown

### Hardware (One-Time)

**Laptop Version:**
- Laptop: $0 (use existing)
- Power bank (20,000mAh): $20-30
- Wireless keyboard: $15-25 (optional)
- **Total: ~$35-55**

**Raspberry Pi Version:**
- Raspberry Pi 4 (4GB): $55
- Pi Camera v3: $25
- Power bank (10,000mAh): $20
- MicroSD 32GB: $10
- Case: $10
- **Total: ~$120**

### Software (Monthly)
- **Local mode:** $0/month (FREE!)
- **Cloud mode:** $0-6/month (optional)

**Compare to alternatives:**
- OrCam MyEye: $3,500
- Aira Service: $89-329/month
- **VisionMate: ~$50-120 one-time** ✅

---

## 📖 Documentation

| Document | Description |
|----------|-------------|
| [README.md](README.md) | This file - project overview |
| [QUICK_SETUP.md](QUICK_SETUP.md) | 5-minute installation guide |
| [RASPBERRY_PI_GUIDE.md](RASPBERRY_PI_GUIDE.md) | Complete Raspberry Pi setup |
| [PRODUCTION_GUIDE.md](PRODUCTION_GUIDE.md) | Advanced deployment |
| [FOR_BLIND_USERS.md](FOR_BLIND_USERS.md) | User manual for blind people |
| [CLOUD_DEPLOYMENT.md](CLOUD_DEPLOYMENT.md) | Cloud server deployment |
| [GITHUB_PUSH_GUIDE.md](GITHUB_PUSH_GUIDE.md) | Publishing to GitHub |

---

## 🔧 Development

### Setup Development Environment

```bash
# Clone repository
git clone https://github.com/yourusername/visionmate.git
cd visionmate

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run tests
python test_camera.py
python test_tts.py
```

### Building from Source

**Python Server:** No build required, runs directly

**Mobile App:**
```bash
# Use automated scripts
./setup_mobile_app.sh    # Mac/Linux
setup_mobile_app.bat     # Windows

# Or manually
cd VisionMateApp
npm install
npm run android  # or npm run ios
```

### No Build Artifacts in Repo

This repository contains **source code only**. Build artifacts are excluded:
- ❌ node_modules/
- ❌ .gradle/
- ❌ build/
- ❌ *.apk, *.ipa
- ❌ Gradle wrapper files

Use the provided setup scripts to build locally.

---

## 🤝 Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

**Areas needing help:**
- iOS app development
- Voice command integration
- Multi-language support
- Testing with blind users
- Improved cloud infrastructure
- Object detection / OCR integration

### Development Workflow

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

---

## 📜 License

**MIT License**

This software is free to use for:
- ✅ Assisting blind/disabled people
- ✅ Personal use
- ✅ Non-profit organizations
- ✅ Educational purposes
- ✅ Commercial use (with attribution)

See [LICENSE](LICENSE) for full details.

---

## ⚠️ Disclaimer

This assistive technology should:
- Be used with consent of all parties
- Respect privacy (blind person controls camera)
- Follow local laws and regulations
- Not be used for surveillance

---

## 📞 Support

### Getting Help
- 📖 Read [documentation](/)
- 🐛 Report [bugs](https://github.com/yourusername/visionmate/issues)
- 💬 Join [discussions](https://github.com/yourusername/visionmate/discussions)

### For Blind Users
- Read [FOR_BLIND_USERS.md](FOR_BLIND_USERS.md)
- Training recommended before first use
- Practice privacy controls (P/ESC/S keys)

---

## ❤️ Impact

**This system helps blind people:**
- 🚶 Navigate unfamiliar places independently
- 🛍️ Shop without constant assistance
- 🏞️ Walk in parks safely
- 🔒 Maintain privacy and dignity
- 🌍 Stay connected to helpers anywhere
- 💪 Gain confidence and independence

**Every deployment helps someone gain freedom!** 🦯✨

---

## 🙏 Acknowledgments

Built to help blind people gain independence and dignity through technology.

**Special thanks to:**
- Blind community for feedback
- Open source contributors
- Raspberry Pi Foundation
- Assistive technology researchers

---

<div align="center">

**Made with ❤️ for blind people everywhere**

*"Technology should empower everyone, regardless of ability."*

[![Star this repo](https://img.shields.io/github/stars/yourusername/visionmate?style=social)](https://github.com/yourusername/visionmate)

**Version 1.0.0** • **January 2026**

</div>
