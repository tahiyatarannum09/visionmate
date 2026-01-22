# VisionMate Mobile App Setup Guide

This guide explains how to build and install the VisionMate Android Application on your mobile device.

## Prerequisites

You need the following installed on your computer:
1.  **Node.js** (Already installed)
2.  **Java Development Kit (JDK 17)**
3.  **Android Studio** (with Android SDK and Command Line Tools)

## Step 1: Prepare the Project

Open a terminal in the `VisionMateApp` folder:
```powershell
cd VisionMateApp
npm install
```

## Step 2: Connect Your Android Device

1.  Enable **Developer Options** on your Android phone (Tap "Build Number" 7 times in Settings).
2.  Enable **USB Debugging**.
3.  Connect your phone to the laptop via USB.
4.  Verify connection:
    ```powershell
    adb devices
    ```
    (You should see your device listed)

## Step 3: Run the App

Run the following command to build and install the app on your phone:

```powershell
npx react-native run-android
```

Additional terminal window (Metro Bundler) will open. Keep it running.

## Troubleshooting

-   **"SDK location not found"**: Create a file `android/local.properties` with:
    `sdk.dir=C:\\Users\\YOUR_USER\\AppData\\Local\\Android\\Sdk`
-   **"Grade build failed"**: Ensure you have JDK 17 installed and `JAVA_HOME` is set.

---

## Alternative: Use the Web Viewer (No Install Required)

If you cannot build the app, you can simply open Chrome on your phone and go to:
**http://10.218.158.197:5002/viewer?code=XXXXXX**
(Replace XXXXXX with the code shown on the laptop)
