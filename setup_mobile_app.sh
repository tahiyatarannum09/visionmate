#!/bin/bash

# VisionMate Mobile App Setup and Build Script
# This script sets up and builds the React Native mobile application

echo "========================================="
echo "VisionMate Mobile App Setup & Build"
echo "========================================="
echo ""

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed!"
    echo "Please install Node.js from: https://nodejs.org/"
    exit 1
fi

echo "✅ Node.js version: $(node --version)"
echo "✅ npm version: $(npm --version)"
echo ""

# Navigate to mobile app directory
cd VisionMateApp || exit

echo "📦 Installing dependencies..."
npm install

echo ""
echo "========================================="
echo "Build Options:"
echo "========================================="
echo "1. Run on Android (development)"
echo "2. Build Android APK (release)"
echo "3. Run on iOS (development, Mac only)"
echo "4. Build iOS IPA (release, Mac only)"
echo "5. Skip build (dependencies only)"
echo ""

read -p "Choose an option (1-5): " choice

case $choice in
    1)
        echo ""
        echo "🚀 Running on Android (development)..."
        echo "Make sure:"
        echo "  - Android device is connected via USB"
        echo "  - USB debugging is enabled"
        echo "  - Or Android emulator is running"
        echo ""
        npm run android
        ;;
    2)
        echo ""
        echo "📦 Building Android APK (release)..."
        cd android
        ./gradlew assembleRelease
        echo ""
        echo "✅ APK built successfully!"
        echo "📍 Location: android/app/build/outputs/apk/release/app-release.apk"
        ;;
    3)
        echo ""
        echo "🚀 Running on iOS (development)..."
        if [[ "$OSTYPE" != "darwin"* ]]; then
            echo "❌ iOS development requires macOS"
            exit 1
        fi
        echo "Installing CocoaPods dependencies..."
        cd ios
        pod install
        cd ..
        npm run ios
        ;;
    4)
        echo ""
        echo "📦 Building iOS IPA (release)..."
        if [[ "$OSTYPE" != "darwin"* ]]; then
            echo "❌ iOS builds require macOS"
            exit 1
        fi
        echo "Building with Xcode..."
        cd ios
        pod install
        xcodebuild -workspace VisionMateApp.xcworkspace \
                   -scheme VisionMateApp \
                   -configuration Release \
                   archive -archivePath ./build/VisionMateApp.xcarchive
        echo "✅ iOS app archived successfully!"
        ;;
    5)
        echo ""
        echo "✅ Dependencies installed!"
        echo "You can now run the app manually:"
        echo "  - Android: npm run android"
        echo "  - iOS: npm run ios"
        ;;
    *)
        echo "❌ Invalid option"
        exit 1
        ;;
esac

echo ""
echo "========================================="
echo "✅ Setup Complete!"
echo "========================================="
