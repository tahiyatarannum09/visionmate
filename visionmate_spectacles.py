"""
VisionMate Spectacles Server - HEADLESS VERSION
For Blind Users - No UI Required

This server:
1. Auto-starts camera
2. Announces pairing code via AUDIO (TTS)
3. Shows code in terminal for helper to read
4. Runs entirely in background
5. Responds to mobile app commands
"""

import os
import cv2
import base64
import socket
import secrets
import threading
import pyttsx3  # Text-to-speech for audio announcements
from datetime import datetime
from flask import Flask, Response, render_template, jsonify, request
from flask_socketio import SocketIO, emit, join_room, leave_room

# Import encryption module
from encryption import VisionMateEncryption, generate_pairing_code, generate_session_token

# Initialize Flask
app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_hex(32)

# SocketIO with threading for Windows compatibility
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Initialize TTS engine for audio announcements
tts_engine = pyttsx3.init()
tts_engine.setProperty('rate', 150)  # Speed of speech
tts_engine.setProperty('volume', 1.0)  # Volume (0.0 to 1.0)

def speak(text):
    """Speak text out loud for blind user."""
    print(f"[AUDIO] Speaking: {text}")
    try:
        tts_engine.say(text)
        tts_engine.runAndWait()
    except Exception as e:
        print(f"[AUDIO ERROR] {e}")

# =============================================================================
# PRIVACY & SECURITY STATE
# =============================================================================

class SessionState:
    """Manages the privacy-first session state."""
    
    def __init__(self):
        self.reset()
    
    def reset(self):
        """Reset all state - used on startup and disconnect."""
        self.pairing_code = None
        self.session_token = None
        self.paired_device_sid = None  # Only ONE device allowed
        self.encryption = VisionMateEncryption()
        self.camera_active = False
        self.privacy_mode = False
        self.stream_enabled = False
        self.connection_time = None
        self.frames_sent = 0
        
    def is_paired(self):
        """Check if a device is currently paired."""
        return self.paired_device_sid is not None
    
    def can_pair(self, provided_code):
        """Check if pairing is allowed with the provided code."""
        if self.is_paired():
            return False  # Already paired - reject new connections
        return self.pairing_code == provided_code
    
    def pair_device(self, sid):
        """Pair with a device."""
        if self.is_paired():
            return False
        self.paired_device_sid = sid
        self.connection_time = datetime.now()
        speak("Mobile device connected successfully")
        return True
    
    def unpair_device(self, sid=None):
        """Unpair device and stop all streaming."""
        if sid is None or sid == self.paired_device_sid:
            self.paired_device_sid = None
            self.stream_enabled = False
            self.camera_active = False
            self.connection_time = None
            speak("Mobile device disconnected")
            return True
        return False


# Global session state
session = SessionState()

# Camera instance
camera = None
camera_lock = threading.Lock()


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def get_local_ip():
    """Get the local IP address for LAN connections."""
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
    """Initialize camera with optimal settings."""
    global camera
    with camera_lock:
        if camera is None or not camera.isOpened():
            camera = cv2.VideoCapture(0)
            camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            camera.set(cv2.CAP_PROP_FPS, 30)
            print("[CAMERA] Camera initialized")
        return camera.isOpened()


def release_camera():
    """Release camera immediately - privacy critical."""
    global camera
    with camera_lock:
        if camera is not None:
            camera.release()
            camera = None
            session.camera_active = False
            print("[PRIVACY] Camera released")


def capture_frame():
    """Capture a single frame from the camera."""
    global camera
    with camera_lock:
        if camera is None or not camera.isOpened():
            return None
        ret, frame = camera.read()
        if not ret:
            return None
        return frame


# =============================================================================
# ROUTES - MINIMAL API (NO UI FOR SPECTACLES)
# =============================================================================

@app.route('/')
def index():
    """Minimal status page - not meant for spectacles user to view."""
    return jsonify({
        'status': 'VisionMate Spectacles Server Running',
        'pairing_code': session.pairing_code,
        'paired': session.is_paired(),
        'camera_active': session.camera_active,
        'message': 'This server has no UI. Use mobile app to connect.'
    })


@app.route('/viewer')
def viewer():
    """Mobile viewer page."""
    code = request.args.get('code', '')
    if code != session.pairing_code:
        return render_template('visionmate_error.html', 
                              error="Invalid pairing code. Please check and try again.")
    
    if session.is_paired():
        return render_template('visionmate_error.html',
                              error="Another device is already connected. Only one viewer is allowed for privacy.")
    
    return render_template('visionmate_viewer.html',
                          session_token=session.session_token,
                          server_public_key=session.encryption.get_public_key_bytes())


@app.route('/status')
def status():
    """Get current connection status."""
    return jsonify({
        'paired': session.is_paired(),
        'camera_active': session.camera_active,
        'privacy_mode': session.privacy_mode,
        'frames_sent': session.frames_sent,
        'pairing_code': session.pairing_code
    })


# =============================================================================
# SOCKETIO EVENTS
# =============================================================================

@socketio.on('connect')
def handle_connect():
    """Handle new socket connection."""
    print(f"[CONN] New connection: {request.sid}")


@socketio.on('disconnect')
def handle_disconnect():
    """Handle disconnection - immediately stop camera if paired device leaves."""
    sid = request.sid
    print(f"[CONN] Disconnected: {sid}")
    
    if sid == session.paired_device_sid:
        print("[PRIVACY] Paired device disconnected - stopping camera")
        release_camera()
        session.unpair_device(sid)
        emit('privacy_activated', {'reason': 'viewer_disconnected'}, broadcast=True)


@socketio.on('pair_request')
def handle_pair_request(data):
    """Handle device pairing request."""
    sid = request.sid
    code = data.get('code', '')
    client_public_key = data.get('public_key', '')
    
    print(f"[PAIR] Pairing request from {sid} with code {code}")
    
    # Check if already paired
    if session.is_paired():
        emit('pair_response', {
            'success': False,
            'error': 'Another device is already connected. Only one viewer allowed for privacy.'
        })
        return
    
    # Validate pairing code
    if code != session.pairing_code:
        emit('pair_response', {
            'success': False,
            'error': 'Invalid pairing code.'
        })
        return
    
    # Perform key exchange (or use fallback mode for HTTP)
    if client_public_key and client_public_key != 'HTTP_FALLBACK_MODE':
        try:
            session.encryption.derive_shared_secret(client_public_key)
            print(f"[PAIR] E2E encryption established")
        except Exception as e:
            print(f"[PAIR] Key exchange failed: {e}, using fallback mode")
    else:
        print(f"[PAIR] HTTP fallback mode - E2E encryption unavailable")
    
    # Pair the device
    if session.pair_device(sid):
        emit('pair_response', {
            'success': True,
            'message': 'Paired successfully. You are the exclusive viewer.'
        })
        print(f"[PAIR] Device {sid} paired successfully")
    else:
        emit('pair_response', {
            'success': False,
            'error': 'Pairing failed.'
        })


@socketio.on('start_stream')
def handle_start_stream():
    """Start camera streaming to paired device."""
    sid = request.sid
    
    if sid != session.paired_device_sid:
        emit('error', {'message': 'Not authorized. Only paired device can control stream.'})
        return
    
    if session.privacy_mode:
        emit('error', {'message': 'Privacy mode is active. Cannot start stream.'})
        return
    
    # Initialize camera
    if init_camera():
        session.camera_active = True
        session.stream_enabled = True
        emit('stream_started', {}, broadcast=True)
        print("[STREAM] Camera streaming started")
        speak("Camera streaming started")
        
        # Start frame transmission in background
        threading.Thread(target=stream_frames, daemon=True).start()
    else:
        emit('error', {'message': 'Failed to access camera.'})
        speak("Camera access failed")


@socketio.on('stop_stream')
def handle_stop_stream(data=None):
    """Stop camera streaming - privacy critical."""
    reason = data.get('reason', 'user_request') if data else 'user_request'
    
    print(f"[PRIVACY] Stop stream requested: {reason}")
    release_camera()
    session.stream_enabled = False
    speak("Camera stopped")
    
    socketio.emit('privacy_activated', {'reason': reason})


@socketio.on('privacy_toggle')
def handle_privacy_toggle(data):
    """Toggle privacy mode - immediately stops all video."""
    sid = request.sid
    
    if sid != session.paired_device_sid:
        return
    
    session.privacy_mode = data.get('enabled', True)
    
    if session.privacy_mode:
        print("[PRIVACY] Privacy mode ACTIVATED by user")
        speak("Privacy mode activated")
        release_camera()
        session.stream_enabled = False
    else:
        speak("Privacy mode deactivated")
    
    socketio.emit('privacy_state', {'enabled': session.privacy_mode})


# =============================================================================
# FRAME STREAMING
# =============================================================================

def stream_frames():
    """Background thread to stream frames (encrypted when available)."""
    while session.stream_enabled and session.camera_active:
        if session.privacy_mode:
            break
        
        frame = capture_frame()
        if frame is None:
            continue
        
        # Encode frame as JPEG
        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
        frame_bytes = buffer.tobytes()
        
        # Send to paired device only
        if session.paired_device_sid:
            try:
                # Try to encrypt if session key is available
                if session.encryption.session_key is not None:
                    encrypted_data, nonce = session.encryption.encrypt_frame(frame_bytes)
                    socketio.emit('encrypted_frame', {
                        'data': encrypted_data,
                        'nonce': nonce,
                        'timestamp': datetime.now().timestamp()
                    }, room=session.paired_device_sid)
                else:
                    # HTTP fallback - send base64 encoded frame directly
                    frame_b64 = base64.b64encode(frame_bytes).decode('utf-8')
                    socketio.emit('encrypted_frame', {
                        'data': frame_b64,
                        'nonce': '',
                        'timestamp': datetime.now().timestamp()
                    }, room=session.paired_device_sid)
                
                session.frames_sent += 1
            except Exception as e:
                print(f"[ERROR] Frame send failed: {e}")
                break
        
        # ~30 FPS
        socketio.sleep(0.033)
    
    print("[STREAM] Frame streaming stopped")


# =============================================================================
# MAIN
# =============================================================================

if __name__ == '__main__':
    ip = get_local_ip()
    
    # Generate pairing code
    session.reset()
    session.pairing_code = generate_pairing_code()
    session.session_token = generate_session_token()
    session.encryption.generate_keypair()
    
    # Auto-initialize camera
    init_camera()
    
    print("=" * 60)
    print("  VisionMate Spectacles - HEADLESS MODE")
    print("  For Blind Users - Audio Announcements Only")
    print("=" * 60)
    print()
    print(f"  Server IP: {ip}")
    print(f"  Pairing Code: {session.pairing_code}")
    print()
    print("  Mobile URL:")
    print(f"  http://{ip}:5002/viewer?code={session.pairing_code}")
    print()
    print("=" * 60)
    
    # Announce pairing code via audio
    speak(f"VisionMate spectacles ready. Pairing code is {' '.join(session.pairing_code)}")
    speak(f"Tell your helper to connect using code {' '.join(session.pairing_code)}")
    
    # Run server
    socketio.run(app, host='0.0.0.0', port=5002, debug=False, 
                 allow_unsafe_werkzeug=True)
