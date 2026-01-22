# How to Install VisionMate as a Mobile App (PWA)

Since building a full Native Android App requires a complex development environment (Android Studio, JDK, SDK), the fastest way to get an "App-like" experience is to install VisionMate as a **Progressive Web App (PWA)**.

This works **immediately** without compiling code.

## Instructions

1.  **Ensure Server is Running**:
    -   Laptop must be running `START_PUBLIC_ACCESS.bat`.

2.  **Open in Chrome on Android**:
    -   Navigate to the link shown on your laptop (e.g., `http://10.218.158.197:5002/viewer?code=XXXXXX`).

3.  **Install to Home Screen**:
    -   Tap the **Chrome Menu** (three dots in top right).
    -   Tap **"Add to Home Screen"** or **"Install App"**.
    -   Name it "VisionMate".

## Result
-   You will get a **VisionMate Icon** on your home screen.
-   When opened, it looks and feels exactly like a native app (Full Screen, No Search Bar).
-   It connects instantly to your laptop.

## For Developers (Native Build)
If you still want to build the native APK source code provided in the `VisionMateApp` folder:
1.  Install **Android Studio**.
2.  Install **JDK 17**.
3.  Run `npx react-native upgrade` inside the folder to regenerate missing Gradle files.
4.  Run `npx react-native run-android`.
