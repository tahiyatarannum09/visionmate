"""
VisionMate Cloud Spectacles - Works Anywhere!
For blind users - connects to cloud server
Helper can connect from ANYWHERE with just a code!
"""

import os
import cv2
import base64
import secrets
import threading
import pyttsx3
import keyboard
import time
from datetime import datetime
from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO
import socketio as sio_client

from encryption import VisionMateEncryption, generate_pairing_code

# ⭐ CLOUD SERVER URL - Change this to your deployed server!
CLOUD_SERVER = "http://localhost:3000"  # Local testing
# CLOUD_SERVER = "https://visionmate-demo.onrender.com"  # Production

# Initialize TTS
tts_engine = pyttsx3.init()
tts_engine.setProperty('rate', 130)
tts_engine.setProperty('volume', 1.0)

def speak(text, urgent=False):
    """Speak text out loud"""
    print(f"[AUDIO] {text}")
    try:
        if urgent:
            tts_engine.stop()
        tts_engine.say(text)
        tts_engine.runAndWait()
    except Exception as e:
        print(f"[AUDIO ERROR] {e}")

class CloudSession:
    def __init__(self):
        self.reset()
    
    def reset(self):
        self.pairing_code = generate_pairing_code()
        self.encryption = VisionMateEncryption()
        self.camera_active = False
        self.privacy_mode = False
        self.stream_enabled = False
        self.helper_connected = False
        self.frames_sent = 0
        self.cloud_socket = None
        
    def toggle_privacy(self):
        """Toggle privacy mode"""
        self.privacy_mode = not self.privacy_mode
        
        if self.privacy_mode:
            speak("Privacy ON. Camera stopped.", urgent=True)
            release_camera()
            self.stream_enabled = False
            if self.cloud_socket:
                self.cloud_socket.emit('privacy_state', {'enabled': True})
        else:
            speak("Privacy OFF. Camera starting.")
            init_camera()
            self.stream_enabled = True
            if self.cloud_socket:
                self.cloud_socket.emit('privacy_state', {'enabled': False})
                threading.Thread(target=stream_frames, daemon=True).start()

session = CloudSession()
camera = None
camera_lock = threading.Lock()

def init_camera():
    """Initialize camera"""
    global camera
    with camera_lock:
        if camera is None or not camera.isOpened():
            try:
                camera = cv2.VideoCapture(0)
                camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
                camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
                camera.set(cv2.CAP_PROP_FPS, 30)
                session.camera_active = True
                print("[CAMERA] Initialized")
                return True
            except Exception as e:
                print(f"[CAMERA ERROR] {e}")
                return False
        return True

def release_camera():
    """Release camera"""
    global camera
    with camera_lock:
        if camera is not None:
            try:
                camera.release()
            except:
                pass
            camera = None
            session.camera_active = False
            print("[PRIVACY] Camera released")

def capture_frame():
    """Capture frame from camera"""
    global camera
    with camera_lock:
        if camera is None or not camera.isOpened():
            return None
        try:
            ret, frame = camera.read()
            return frame if ret else None
        except:
            return None

def stream_frames():
    """Stream frames to helper via cloud"""
    print("[STREAM] Starting frame transmission to cloud")
    
    while session.stream_enabled and session.camera_active and session.helper_connected:
        if session.privacy_mode:
            break
        
        frame = capture_frame()
        if frame is None:
            time.sleep(0.1)
            continue
        
        try:
            # Encode as JPEG
            _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            frame_bytes = buffer.tobytes()
            frame_b64 = base64.b64encode(frame_bytes).decode('utf-8')
            
            # Send to cloud server (which forwards to helper)
            if session.cloud_socket and session.cloud_socket.connected:
                session.cloud_socket.emit('video_frame', {
                    'data': frame_b64,
                    'timestamp': datetime.now().timestamp()
                })
                
                session.frames_sent += 1
                if session.frames_sent % 30 == 0:  # Every second at 30fps
                    print(f"[STREAM] Sent {session.frames_sent} frames")
        except Exception as e:
            print(f"[STREAM ERROR] {e}")
            time.sleep(0.1)
            continue
        
        time.sleep(0.033)  # ~30 FPS
    
    print("[STREAM] Frame transmission stopped")

def setup_keyboard_shortcuts():
    """Setup privacy controls"""
    
    def on_privacy_toggle():
        print("[KEYBOARD] Privacy toggle")
        session.toggle_privacy()
    
    def on_emergency_stop():
        print("[KEYBOARD] Emergency stop")
        if not session.privacy_mode:
            session.privacy_mode = True
            speak("Emergency stop activated.", urgent=True)
            release_camera()
            session.stream_enabled = False
            if session.cloud_socket:
                session.cloud_socket.emit('privacy_state', {'enabled': True})
    
    def on_status_check():
        if session.helper_connected:
            status = "OFF" if session.privacy_mode else "ON"
            speak(f"Status: Helper connected. Camera {status}.")
        else:
            speak("Status: No helper connected. Waiting.")
    
    try:
        keyboard.add_hotkey('p', on_privacy_toggle)
        keyboard.add_hotkey('esc', on_emergency_stop)
        keyboard.add_hotkey('s', on_status_check)
        
        speak("Keyboard controls ready.")
        print("[KEYBOARD] Controls registered: P=Privacy, ESC=Emergency, S=Status")
        return True
    except Exception as e:
        print(f"[KEYBOARD ERROR] {e}")
        return False

def connect_to_cloud():
    """Connect to cloud signaling server"""
    print(f"[CLOUD] Connecting to: {CLOUD_SERVER}")
    speak("Connecting to cloud server...")
    
    try:
        # Create socket.io client
        sio = sio_client.Client(reconnection=True)
        
        @sio.on('connect')
        def on_connect():
            print("[CLOUD] Connected to cloud server")
            speak("Connected to cloud server.")
            
            # Register as spectacles
            sio.emit('register_spectacles', {
                'pairing_code': session.pairing_code
            })
        
        @sio.on('registered')
        def on_registered(data):
            print(f"[CLOUD] Registered: {data}")
            speak("Registration successful. Ready for helper.")
            session.cloud_socket = sio
        
        @sio.on('helper_connected')
        def on_helper_connected():
            print("[CLOUD] Helper connected!")
            speak("Helper connected. Starting camera.", urgent=True)
            session.helper_connected = True
            
            if not session.privacy_mode:
                init_camera()
                session.stream_enabled = True
                threading.Thread(target=stream_frames, daemon=True).start()
        
        @sio.on('peer_disconnected')
        def on_peer_disconnected(data):
            print(f"[CLOUD] Peer disconnected: {data}")
            speak("Helper disconnected.", urgent=True)
            session.helper_connected = False
            session.stream_enabled = False
            release_camera()
        
        @sio.on('disconnect')
        def on_disconnect():
            print("[CLOUD] Disconnected from cloud server")
            speak("Disconnected from cloud server.", urgent=True)
            session.helper_connected = False
            session.stream_enabled = False
        
        @sio.on('error')
        def on_error(data):
            print(f"[CLOUD ERROR] {data}")
            speak(f"Cloud error: {data.get('message', 'Unknown error')}")
        
        # Connect to cloud server
        sio.connect(CLOUD_SERVER, transports=['websocket', 'polling'])
        
        return sio
        
    except Exception as e:
        print(f"[CLOUD ERROR] {e}")
        speak(f"Failed to connect to cloud server. Error: {str(e)}")
        return None

if __name__ == '__main__':
    print()
    print("=" * 70)
    print("  VisionMate Cloud Spectacles - Works Anywhere!")
    print("=" * 70)
    print()
    
    # Initialize session
    session.reset()
    session.encryption.generate_keypair()
    
    # Setup keyboard controls
    setup_keyboard_shortcuts()
    
    # Connect to cloud
    cloud_socket = connect_to_cloud()
    
    if cloud_socket:
        print()
        print("=" * 70)
        print("  SPECTACLES READY - CLOUD MODE")
        print("=" * 70)
        print()
        print(f"  Cloud Server: {CLOUD_SERVER}")
        print(f"  Pairing Code: {session.pairing_code}")
        print()
        print("  HELPER INSTRUCTIONS:")
        print(f"  1. Helper opens VisionMate app")
        print(f"  2. Helper enters pairing code: {session.pairing_code}")
        print(f"  3. Helper taps Connect")
        print(f"  4. Works from ANYWHERE in the world!")
        print()
        print("  PRIVACY CONTROLS:")
        print("    P = Toggle privacy mode")
        print("    ESC = Emergency stop")
        print("    S = Status check")
        print()
        print("=" * 70)
        print()
        
        # Audio announcement
        speak(f"VisionMate cloud spectacles ready.")
        speak(f"Pairing code is: {' '.join(session.pairing_code)}")
        speak("Tell your helper this code. They can connect from anywhere.")
        
        # Keep running
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n[SHUTDOWN] Stopping...")
            speak("Shutting down spectacles system.")
            release_camera()
            if cloud_socket:
                cloud_socket.disconnect()
    else:
        print()
        print("[ERROR] Failed to connect to cloud server!")
        print()
        print("SOLUTIONS:")
        print("1. Check internet connection")
        print(f"2. Verify cloud server URL: {CLOUD_SERVER}")
        print("3. Make sure cloud server is deployed and running")
        print()
        speak("Failed to connect to cloud server. Please check internet connection.")
        input("Press Enter to exit...")
