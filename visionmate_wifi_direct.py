"""
VisionMate Spectacles - WiFi Direct Mode
Creates its own WiFi hotspot - NO ROUTER NEEDED!

For blind users: Just run this script, laptop becomes WiFi hotspot
"""

import os
import cv2
import base64
import secrets
import threading
import pyttsx3
import subprocess
import time
from datetime import datetime
from flask import Flask, Response, render_template, jsonify, request
from flask_socketio import SocketIO, emit

# Import modules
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

# Session state (same as before)
class SessionState:
    def __init__(self):
        self.reset()
    
    def reset(self):
        self.pairing_code = None
        self.session_token = None
        self.paired_device_sid = None
        self.encryption = VisionMateEncryption()
        self.camera_active = False
        self.privacy_mode = False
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

session = SessionState()
camera = None
camera_lock = threading.Lock()

# Camera functions (same as before)
def init_camera():
    global camera
    with camera_lock:
        if camera is None or not camera.isOpened():
            camera = cv2.VideoCapture(0)
            camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            camera.set(cv2.CAP_PROP_FPS, 30)
            print("[CAMERA] Initialized")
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

# Routes (same as before)
@app.route('/')
def index():
    return jsonify({
        'status': 'VisionMate WiFi Direct - Running',
        'pairing_code': session.pairing_code,
        'wifi_ssid': 'VisionMate_Spectacles'
    })

@app.route('/viewer')
def viewer():
    code = request.args.get('code', '')
    if code != session.pairing_code:
        return render_template('visionmate_error.html', 
                              error="Invalid pairing code")
    if session.is_paired():
        return render_template('visionmate_error.html',
                              error="Another device already connected")
    return render_template('visionmate_viewer.html',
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
    
    # Setup encryption if possible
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
    
    if init_camera():
        session.camera_active = True
        session.stream_enabled = True
        emit('stream_started', {}, broadcast=True)
        speak("Camera streaming started")
        threading.Thread(target=stream_frames, daemon=True).start()

@socketio.on('stop_stream')
def handle_stop_stream(data=None):
    release_camera()
    session.stream_enabled = False
    speak("Camera stopped")
    socketio.emit('privacy_activated', {'reason': 'user_request'})

@socketio.on('privacy_toggle')
def handle_privacy_toggle(data):
    if request.sid != session.paired_device_sid:
        return
    
    session.privacy_mode = data.get('enabled', True)
    if session.privacy_mode:
        speak("Privacy mode on")
        release_camera()
        session.stream_enabled = False
    else:
        speak("Privacy mode off")
    socketio.emit('privacy_state', {'enabled': session.privacy_mode})

# Streaming function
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
    HOTSPOT_IP = "192.168.137.1"  # Windows default hotspot IP
    
    print()
    print("=" * 70)
    print("  VisionMate Spectacles - WiFi Direct Mode")
    print("  NO ROUTER NEEDED - Direct Connection Only")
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
        
        print()
        print("=" * 70)
        print("  SPECTACLES READY - WiFi Direct Active")
        print("=" * 70)
        print()
        print(f"  WiFi Network: {HOTSPOT_SSID}")
        print(f"  WiFi Password: {HOTSPOT_PASSWORD}")
        print()
        print(f"  Pairing Code: {session.pairing_code}")
        print()
        print("  MOBILE SETUP:")
        print(f"  1. Connect phone to WiFi: {HOTSPOT_SSID}")
        print(f"  2. Open browser, go to:")
        print(f"     http://{HOTSPOT_IP}:5002/viewer?code={session.pairing_code}")
        print()
        print("=" * 70)
        print()
        
        # Audio announcements
        speak(f"WiFi network name is: Vision Mate Spectacles")
        speak(f"WiFi password is: Vision 2024")
        speak(f"Pairing code is: {' '.join(session.pairing_code)}")
        speak("Tell your helper to connect phone to this WiFi network first")
        
        # Run server
        try:
            socketio.run(app, host='0.0.0.0', port=5002, debug=False,
                        allow_unsafe_werkzeug=True)
        finally:
            # Cleanup
            release_camera()
            speak("Stopping WiFi hotspot")
            stop_wifi_hotspot()
    else:
        print()
        print("[ERROR] Failed to create WiFi hotspot!")
        print()
        print("SOLUTIONS:")
        print("1. Right-click this script > Run as Administrator")
        print("2. Check WiFi adapter supports hosted network:")
        print("   netsh wlan show drivers")
        print("   Look for: 'Hosted network supported: Yes'")
        print()
        speak("Failed to create WiFi hotspot. Please run as administrator")
        input("Press Enter to exit...")
