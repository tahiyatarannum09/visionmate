"""
VisionMate - TEST VERSION
Works on existing WiFi (no admin needed)
Privacy control still with blind person via keyboard
"""

import os
import cv2
import base64
import socket
import secrets
import threading
import pyttsx3
import keyboard
from datetime import datetime
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit

from encryption import VisionMateEncryption, generate_pairing_code, generate_session_token

app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_hex(32)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# TTS
tts_engine = pyttsx3.init()
tts_engine.setProperty('rate', 140)
tts_engine.setProperty('volume', 1.0)

def speak(text):
    print(f"[AUDIO] {text}")
    try:
        tts_engine.say(text)
        tts_engine.runAndWait()
    except Exception as e:
        print(f"[AUDIO ERROR] {e}")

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
    
    def toggle_privacy(self):
        self.privacy_mode = not self.privacy_mode
        
        if self.privacy_mode:
            speak("Privacy mode ON. Camera stopped. Helper cannot see.")
            release_camera()
            self.stream_enabled = False
            socketio.emit('privacy_state', {'enabled': True, 'message': 'Privacy mode by spectacles wearer'})
        else:
            speak("Privacy mode OFF. Camera starting.")
            init_camera()
            self.stream_enabled = True
            if self.paired_device_sid:
                threading.Thread(target=stream_frames, daemon=True).start()
            socketio.emit('privacy_state', {'enabled': False, 'message': 'Camera active'})

session = SessionState()
camera = None
camera_lock = threading.Lock()

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.5)
        s.connect(('10.255.255.255', 1))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return '127.0.0.1'

def init_camera():
    global camera
    with camera_lock:
        if camera is None or not camera.isOpened():
            camera = cv2.VideoCapture(0)
            camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            camera.set(cv2.CAP_PROP_FPS, 30)
            session.camera_active = True
        return camera.isOpened()

def release_camera():
    global camera
    with camera_lock:
        if camera is not None:
            camera.release()
            camera = None
            session.camera_active = False

def capture_frame():
    global camera
    with camera_lock:
        if camera is None or not camera.isOpened():
            return None
        ret, frame = camera.read()
        return frame if ret else None

def setup_keyboard_shortcuts():
    def on_privacy_toggle():
        session.toggle_privacy()
    
    def on_emergency_stop():
        session.privacy_mode = True
        speak("Emergency stop activated")
        release_camera()
        session.stream_enabled = False
        socketio.emit('privacy_state', {'enabled': True, 'message': 'Emergency stop'})
    
    keyboard.add_hotkey('p', on_privacy_toggle)
    keyboard.add_hotkey('esc', on_emergency_stop)
    
    speak("Privacy controls ready. Press P to toggle privacy. Press Escape for emergency stop.")

@app.route('/')
def index():
    return jsonify({'status': 'VisionMate TEST', 'pairing_code': session.pairing_code})

@app.route('/viewer')
def viewer():
    code = request.args.get('code', '')
    if code != session.pairing_code:
        return render_template('visionmate_error.html', error="Invalid pairing code")
    if session.is_paired():
        return render_template('visionmate_error.html', error="Another device already connected")
    return render_template('visionmate_viewer.html',
                          session_token=session.session_token,
                          server_public_key=session.encryption.get_public_key_bytes())

@socketio.on('connect')
def handle_connect():
    print(f"[CONN] New connection: {request.sid}")

@socketio.on('disconnect')
def handle_disconnect():
    sid = request.sid
    if sid == session.paired_device_sid:
        release_camera()
        session.unpair_device(sid)

@socketio.on('pair_request')
def handle_pair_request(data):
    sid = request.sid
    code = data.get('code', '')
    
    if session.is_paired():
        emit('pair_response', {'success': False, 'error': 'Already paired'})
        return
    
    if code != session.pairing_code:
        emit('pair_response', {'success': False, 'error': 'Invalid code'})
        return
    
    client_public_key = data.get('public_key', '')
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
    
    if session.privacy_mode:
        emit('error', {'message': 'Privacy mode is active'})
        speak("Cannot start stream. Privacy mode is on.")
        return
    
    if init_camera():
        session.stream_enabled = True
        emit('stream_started', {}, broadcast=True)
        speak("Camera streaming started")
        threading.Thread(target=stream_frames, daemon=True).start()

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

if __name__ == '__main__':
    ip = get_local_ip()
    
    session.reset()
    session.pairing_code = generate_pairing_code()
    session.session_token = generate_session_token()
    session.encryption.generate_keypair()
    
    init_camera()
    setup_keyboard_shortcuts()
    
    print("=" * 70)
    print("  VisionMate TEST VERSION (No Admin Needed)")
    print("  Uses Existing WiFi Network")
    print("=" * 70)
    print()
    print(f"  Server IP: {ip}")
    print(f"  Pairing Code: {session.pairing_code}")
    print()
    print("  PRIVACY CONTROLS:")
    print("    Press 'P' = Toggle privacy")
    print("    Press 'ESC' = Emergency stop")
    print()
    print("  MOBILE URL:")
    print(f"  http://{ip}:5002/viewer?code={session.pairing_code}")
    print()
    print("=" * 70)
    
    speak("VisionMate spectacles ready")
    speak(f"Pairing code is {' '.join(session.pairing_code)}")
    speak("Connect mobile to same WiFi network")
    
    socketio.run(app, host='0.0.0.0', port=5002, debug=False, allow_unsafe_werkzeug=True)
