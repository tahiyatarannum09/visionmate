"""
VisionMate Spectacles - WiFi Direct + Privacy Control
CORRECTED VERSION:

1. WiFi Direct - Laptop creates hotspot (WiFi as PROTOCOL)
2. Privacy control - BLIND PERSON controls via keyboard/voice
3. Mobile - Just viewer, NO control buttons
"""

import os
import cv2
import base64
import secrets
import threading
import pyttsx3
import subprocess
import time
import keyboard  # For keyboard shortcuts
from datetime import datetime
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit

from encryption import VisionMateEncryption, generate_pairing_code, generate_session_token
from wifi_direct import create_wifi_hotspot, stop_wifi_hotspot

# Initialize Flask
app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_hex(32)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Initialize TTS
tts_engine = pyttsx3.init()
tts_engine.setProperty('rate', 140)
tts_engine.setProperty('volume', 1.0)

def speak(text):
    """Speak text out loud."""
    print(f"[AUDIO] {text}")
    try:
        tts_engine.say(text)
        tts_engine.runAndWait()
    except Exception as e:
        print(f"[AUDIO ERROR] {e}")

# Session state
class SessionState:
    def __init__(self):
        self.reset()
    
    def reset(self):
        self.pairing_code = None
        self.session_token = None
        self.paired_device_sid = None
        self.encryption = VisionMateEncryption()
        self.camera_active = False
        self.privacy_mode = False  # Controlled by BLIND PERSON only
        self.stream_enabled = False
        self.connection_time = None
        self.frames_sent = 0
        
    def is_paired(self):
        return self.paired_device_sid is not None
    
    def pair_device(self, sid):
        if self.is_paired():
            return False
        self.paired_device_sid = sid
        self.connection_time = datetime.now()
        speak("Mobile device connected")
        return True
    
    def unpair_device(self, sid=None):
        if sid is None or sid == self.paired_device_sid:
            self.paired_device_sid = None
            self.stream_enabled = False
            self.camera_active = False
            speak("Mobile device disconnected")
            return True
        return False
    
    def toggle_privacy(self):
        """Toggle privacy mode - CONTROLLED BY BLIND PERSON"""
        self.privacy_mode = not self.privacy_mode
        
        if self.privacy_mode:
            speak("Privacy mode ON. Camera stopped. Helper cannot see.")
            release_camera()
            self.stream_enabled = False
            # Notify mobile
            socketio.emit('privacy_state', {'enabled': True, 'message': 'Privacy mode activated by spectacles wearer'})
        else:
            speak("Privacy mode OFF. Camera starting.")
            init_camera()
            self.stream_enabled = True
            # Restart streaming if paired
            if self.paired_device_sid:
                threading.Thread(target=stream_frames, daemon=True).start()
            socketio.emit('privacy_state', {'enabled': False, 'message': 'Camera active'})

session = SessionState()
camera = None
camera_lock = threading.Lock()

# Camera functions
def init_camera():
    global camera
    with camera_lock:
        if camera is None or not camera.isOpened():
            camera = cv2.VideoCapture(0)
            camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            camera.set(cv2.CAP_PROP_FPS, 30)
            print("[CAMERA] Initialized")
            session.camera_active = True
        return camera.isOpened()

def release_camera():
    global camera
    with camera_lock:
        if camera is not None:
            camera.release()
            camera = None
            session.camera_active = False
            print("[PRIVACY] Camera released")

def capture_frame():
    global camera
    with camera_lock:
        if camera is None or not camera.isOpened():
            return None
        ret, frame = camera.read()
        return frame if ret else None

# Keyboard shortcuts for blind person
def setup_keyboard_shortcuts():
    """Setup keyboard shortcuts for privacy control."""
    
    def on_privacy_toggle():
        """Called when blind person presses P key."""
        print("[KEYBOARD] Privacy toggle pressed")
        session.toggle_privacy()
    
    def on_emergency_stop():
        """Called when blind person presses ESC."""
        print("[KEYBOARD] Emergency stop pressed")
        session.privacy_mode = True
        speak("Emergency stop activated")
        release_camera()
        session.stream_enabled = False
        socketio.emit('privacy_state', {'enabled': True, 'message': 'Emergency stop'})
    
    # Register hotkeys
    keyboard.add_hotkey('p', on_privacy_toggle)  # P key = Privacy toggle
    keyboard.add_hotkey('esc', on_emergency_stop)  # ESC = Emergency stop
    
    speak("Privacy controls ready. Press P to toggle privacy. Press Escape for emergency stop.")
    print("[KEYBOARD] Hotkeys registered:")
    print("  P key = Toggle privacy mode")
    print("  ESC key = Emergency stop")

# Routes
@app.route('/')
def index():
    return jsonify({
        'status': 'VisionMate WiFi Direct',
        'pairing_code': session.pairing_code,
        'privacy_mode': session.privacy_mode
    })

@app.route('/viewer')
def viewer():
    """Mobile viewer - NO CONTROL BUTTONS, just view"""
    code = request.args.get('code', '')
    if code != session.pairing_code:
        return render_template('visionmate_error.html', 
                              error="Invalid pairing code")
    if session.is_paired():
        return render_template('visionmate_error.html',
                              error="Another device already connected")
    
    # Return viewer WITHOUT privacy button
    return render_template('visionmate_viewer_readonly.html',
                          session_token=session.session_token,
                          server_public_key=session.encryption.get_public_key_bytes())

# Socket events
@socketio.on('connect')
def handle_connect():
    print(f"[CONN] New connection: {request.sid}")

@socketio.on('disconnect')
def handle_disconnect():
    sid = request.sid
    if sid == session.paired_device_sid:
        print("[PRIVACY] Paired device disconnected")
        release_camera()
        session.unpair_device(sid)

@socketio.on('pair_request')
def handle_pair_request(data):
    sid = request.sid
    code = data.get('code', '')
    client_public_key = data.get('public_key', '')
    
    if session.is_paired():
        emit('pair_response', {'success': False, 'error': 'Already paired'})
        return
    
    if code != session.pairing_code:
        emit('pair_response', {'success': False, 'error': 'Invalid code'})
        return
    
    if client_public_key and client_public_key != 'HTTP_FALLBACK_MODE':
        try:
            session.encryption.derive_shared_secret(client_public_key)
        except:
            pass
    
    if session.pair_device(sid):
        emit('pair_response', {'success': True, 'message': 'Connected'})

@socketio.on('start_stream')
def handle_start_stream():
    if request.sid != session.paired_device_sid:
        return
    
    # Only start if privacy mode is OFF
    if session.privacy_mode:
        emit('error', {'message': 'Privacy mode is active'})
        speak("Cannot start stream. Privacy mode is on.")
        return
    
    if init_camera():
        session.stream_enabled = True
        emit('stream_started', {}, broadcast=True)
        speak("Camera streaming started")
        threading.Thread(target=stream_frames, daemon=True).start()

# Streaming
def stream_frames():
    while session.stream_enabled and session.camera_active:
        if session.privacy_mode:
            break
        
        frame = capture_frame()
        if frame is None:
            continue
        
        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
        frame_bytes = buffer.tobytes()
        
        if session.paired_device_sid:
            try:
                if session.encryption.session_key is not None:
                    encrypted_data, nonce = session.encryption.encrypt_frame(frame_bytes)
                    socketio.emit('encrypted_frame', {
                        'data': encrypted_data,
                        'nonce': nonce,
                        'timestamp': datetime.now().timestamp()
                    }, room=session.paired_device_sid)
                else:
                    frame_b64 = base64.b64encode(frame_bytes).decode('utf-8')
                    socketio.emit('encrypted_frame', {
                        'data': frame_b64,
                        'nonce': '',
                        'timestamp': datetime.now().timestamp()
                    }, room=session.paired_device_sid)
                
                session.frames_sent += 1
            except Exception as e:
                print(f"[ERROR] {e}")
                break
        
        socketio.sleep(0.033)

# Main
if __name__ == '__main__':
    HOTSPOT_SSID = "VisionMate_Spectacles"
    HOTSPOT_PASSWORD = "Vision2024"
    HOTSPOT_IP = "192.168.137.1"
    
    print()
    print("=" * 70)
    print("  VisionMate - WiFi Direct + Blind Person Privacy Control")
    print("=" * 70)
    print()
    
    # Create WiFi hotspot
    speak("Creating WiFi hotspot")
    if create_wifi_hotspot(HOTSPOT_SSID, HOTSPOT_PASSWORD):
        speak("WiFi hotspot created successfully")
        time.sleep(2)
        
        # Generate pairing code
        session.reset()
        session.pairing_code = generate_pairing_code()
        session.session_token = generate_session_token()
        session.encryption.generate_keypair()
        
        # Initialize camera
        init_camera()
        
        # Setup keyboard shortcuts for blind person
        setup_keyboard_shortcuts()
        
        print()
        print("=" * 70)
        print("  SPECTACLES READY")
        print("=" * 70)
        print()
        print(f"  WiFi Network: {HOTSPOT_SSID}")
        print(f"  WiFi Password: {HOTSPOT_PASSWORD}")
        print()
        print(f"  Pairing Code: {session.pairing_code}")
        print()
        print("  PRIVACY CONTROLS (For Blind Person):")
        print("    Press 'P' key = Toggle privacy mode")
        print("    Press 'ESC' key = Emergency stop")
        print()
        print("  MOBILE SETUP:")
        print(f"    1. Connect phone WiFi to: {HOTSPOT_SSID}")
        print(f"    2. Browser: http://{HOTSPOT_IP}:5002/viewer?code={session.pairing_code}")
        print()
        print("=" * 70)
        print()
        
        # Audio announcements
        speak(f"WiFi network: VisionMate Spectacles")
        speak(f"Password: Vision 2024")
        speak(f"Pairing code: {' '.join(session.pairing_code)}")
        
        # Run server
        try:
            socketio.run(app, host='0.0.0.0', port=5002, debug=False,
                        allow_unsafe_werkzeug=True)
        finally:
            release_camera()
            speak("Stopping WiFi hotspot")
            stop_wifi_hotspot()
    else:
        print()
        print("[ERROR] Failed to create WiFi hotspot!")
        print("SOLUTION: Right-click START_WIFI_DIRECT.bat > Run as Administrator")
        speak("Failed to create WiFi hotspot. Please run as administrator")
        input("Press Enter to exit...")
