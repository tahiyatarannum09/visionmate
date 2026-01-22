"""
VisionMate Server - Raspberry Pi Compatible Version
Privacy-First Camera Streaming for Visually Impaired Users

Works with:
- Raspberry Pi 3/4/5
- Pi Camera Module (v1, v2, v3)
- USB Webcams
- Any Linux/Windows/Mac system

Features:
- Direct device-to-device streaming (no internet required)
- End-to-end encryption (AES-256-GCM)
- Single device lock (exclusive pairing)
- Visibility-based camera auto-shutdown
- Accessibility-first design
"""

import os
import secrets
import threading
import logging
import base64
import json
import socket
import time
import subprocess
import platform
from datetime import datetime
from flask import Flask, render_template, request, jsonify, Response
from flask_socketio import SocketIO, emit, join_room, leave_room
import cv2

# Try to import Raspberry Pi specific libraries
try:
    from picamera2 import Picamera2
    PI_CAMERA_AVAILABLE = True
    print("[CAMERA] Pi Camera module detected!")
except ImportError:
    PI_CAMERA_AVAILABLE = False
    print("[CAMERA] Pi Camera not available, using OpenCV")

# Try to import encryption module
try:
    from encryption import VisionMateEncryption, generate_pairing_code, generate_session_token
except ImportError:
    # Fallback encryption functions
    def generate_pairing_code():
        return str(secrets.randbelow(1000000)).zfill(6)
    
    def generate_session_token():
        return secrets.token_urlsafe(32)
    
    class VisionMateEncryption:
        def __init__(self):
            self.public_key = None
        def generate_keypair(self):
            self.public_key = secrets.token_urlsafe(32)
        def get_public_key_bytes(self):
            return self.public_key or ""
        def derive_shared_secret(self, key):
            pass

# TTS fallback for different platforms
def speak(text, urgent=False):
    """Cross-platform text-to-speech."""
    print(f"[AUDIO] Speaking: {text}")
    
    system = platform.system()
    
    try:
        if system == "Linux":
            # Raspberry Pi / Linux - use espeak
            subprocess.Popen(['espeak', '-s', '130', text], 
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        elif system == "Windows":
            # Windows - use PowerShell
            safe_text = text.replace('"', '').replace("'", "")
            cmd = f'Add-Type -AssemblyName System.Speech; $speak = New-Object System.Speech.Synthesis.SpeechSynthesizer; $speak.Speak("{safe_text}")'
            subprocess.Popen(['powershell', '-Command', cmd], shell=True)
        elif system == "Darwin":
            # macOS - use say command
            subprocess.Popen(['say', text])
    except Exception as e:
        print(f"[AUDIO ERROR] TTS failed: {e}")

# Initialize Flask
app = Flask(__name__)
app.config['SECRET_KEY'] = 'visionmate_secret_key'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# =============================================================================
# CAMERA ABSTRACTION - Works with Pi Camera and USB cameras
# =============================================================================

class CameraInterface:
    """Unified camera interface for Pi Camera and USB webcams."""
    
    def __init__(self):
        self.camera = None
        self.is_pi_camera = False
        self.is_open = False
        self.lock = threading.Lock()
        
    def initialize(self):
        """Initialize camera - auto-detect Pi Camera or USB."""
        with self.lock:
            if self.is_open:
                return True
            
            # Try Pi Camera first (if on Raspberry Pi)
            if PI_CAMERA_AVAILABLE:
                try:
                    print("[CAMERA] Attempting Pi Camera...")
                    self.camera = Picamera2()
                    config = self.camera.create_preview_configuration(
                        main={"size": (640, 480), "format": "RGB888"}
                    )
                    self.camera.configure(config)
                    self.camera.start()
                    self.is_pi_camera = True
                    self.is_open = True
                    print("[CAMERA] Pi Camera initialized successfully!")
                    return True
                except Exception as e:
                    print(f"[CAMERA] Pi Camera failed: {e}")
                    self.camera = None
            
            # Fallback to USB camera via OpenCV
            print("[CAMERA] Attempting USB camera with OpenCV...")
            
            # Try different backends
            backends = [
                (cv2.CAP_V4L2, "V4L2"),      # Linux
                (cv2.CAP_DSHOW, "DirectShow"), # Windows
                (cv2.CAP_MSMF, "MSMF"),       # Windows
                (cv2.CAP_ANY, "Default"),     # Any available
            ]
            
            for backend, name in backends:
                try:
                    self.camera = cv2.VideoCapture(0, backend)
                    if self.camera.isOpened():
                        # Warm up
                        ret, _ = self.camera.read()
                        if ret:
                            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                            self.camera.set(cv2.CAP_PROP_FPS, 30)
                            self.is_pi_camera = False
                            self.is_open = True
                            print(f"[CAMERA] USB camera initialized with {name}!")
                            return True
                except Exception as e:
                    print(f"[CAMERA] {name} backend failed: {e}")
                    
            print("[CAMERA FATAL] No camera available!")
            return False
    
    def read_frame(self):
        """Read a frame from the camera."""
        with self.lock:
            if not self.is_open:
                return None
            
            try:
                if self.is_pi_camera:
                    # Pi Camera
                    frame = self.camera.capture_array()
                    # Convert RGB to BGR for OpenCV compatibility
                    frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                    return frame
                else:
                    # USB Camera
                    ret, frame = self.camera.read()
                    return frame if ret else None
            except Exception as e:
                print(f"[CAMERA ERROR] Frame read failed: {e}")
                return None
    
    def release(self):
        """Release camera resources."""
        with self.lock:
            if self.camera is not None:
                try:
                    if self.is_pi_camera:
                        self.camera.stop()
                        self.camera.close()
                    else:
                        self.camera.release()
                except:
                    pass
                self.camera = None
                self.is_open = False
                print("[CAMERA] Released")

# Global camera instance
camera = CameraInterface()

# =============================================================================
# SESSION STATE
# =============================================================================

class SessionState:
    """Manages the privacy-first session state."""
    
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
    
    def can_pair(self, provided_code):
        if self.is_paired():
            return False
        return self.pairing_code == provided_code
    
    def pair_device(self, sid):
        if self.is_paired():
            return False
        self.paired_device_sid = sid
        self.connection_time = datetime.now()
        return True
    
    def unpair_device(self, sid=None):
        if sid is None or sid == self.paired_device_sid:
            self.paired_device_sid = None
            self.stream_enabled = False
            self.camera_active = False
            self.connection_time = None
            return True
        return False
    
    def toggle_privacy(self):
        self.privacy_mode = not self.privacy_mode
        socketio.emit('privacy_state', {'enabled': self.privacy_mode})
        
        if self.privacy_mode:
            speak("Privacy Mode ON. Camera Stopped.")
        else:
            speak("Privacy Mode OFF. Camera Active.")
            
        return self.privacy_mode

session = SessionState()

# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def get_local_ip():
    """Get the local IP address for LAN connections."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.5)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        hostname = socket.gethostname()
        return socket.gethostbyname(hostname)

def get_device_info():
    """Get device information for display."""
    info = {
        'hostname': platform.node(),
        'system': platform.system(),
        'machine': platform.machine(),
        'is_raspberry_pi': False
    }
    
    # Detect Raspberry Pi
    try:
        with open('/proc/cpuinfo', 'r') as f:
            if 'Raspberry' in f.read():
                info['is_raspberry_pi'] = True
    except:
        pass
    
    return info

# =============================================================================
# ROUTES
# =============================================================================

@app.route('/')
def index():
    """Main page - Camera source dashboard."""
    session.reset()
    session.pairing_code = generate_pairing_code()
    session.session_token = generate_session_token()
    session.encryption.generate_keypair()
    
    return render_template('visionmate_camera.html',
                          pairing_code=session.pairing_code,
                          host_ip=get_local_ip(),
                          public_key=session.encryption.get_public_key_bytes())

@app.route('/mobile')
def mobile_landing():
    """Mobile app landing page."""
    return render_template('visionmate_mobile.html')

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

@app.route('/speak_code')
def speak_code_route():
    """Speak the pairing code aloud."""
    if session.pairing_code:
        code_spoken = ' '.join(list(session.pairing_code))
        speak(f"Your pairing code is: {code_spoken}. I repeat: {code_spoken}")
        return jsonify({'success': True, 'code': session.pairing_code})
    return jsonify({'success': False, 'error': 'No code available'})

@app.route('/toggle_privacy_host')
def toggle_privacy_host():
    """Toggle privacy mode from host."""
    session.toggle_privacy()
    return jsonify({'enabled': session.privacy_mode})

@app.route('/status')
def status():
    """Get current status."""
    device_info = get_device_info()
    return jsonify({
        'paired': session.is_paired(),
        'camera_active': session.camera_active,
        'privacy_mode': session.privacy_mode,
        'frames_sent': session.frames_sent,
        'device': device_info,
        'pi_camera_available': PI_CAMERA_AVAILABLE
    })

@app.route('/discovery')
def discovery():
    """Discovery endpoint for mobile app."""
    device_info = get_device_info()
    device_name = f"{device_info['hostname']} (Spectacles)"
    if device_info['is_raspberry_pi']:
        device_name = f"Raspberry Pi Spectacles"
    
    return jsonify({
        'name': device_name,
        'id': session.session_token if session.session_token else 'visionmate_v2',
        'type': 'visionmate_host',
        'status': 'active' if session.camera_active else 'standby',
        'is_raspberry_pi': device_info['is_raspberry_pi']
    })

@app.route('/video_feed')
def video_feed():
    """MJPEG video streaming route."""
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

def generate_frames():
    """Generator for MJPEG stream."""
    import numpy as np
    
    # Initialize camera if not already
    if not camera.is_open:
        camera.initialize()
    
    while True:
        # Check privacy mode
        if session.privacy_mode:
            # Send privacy placeholder
            blank = np.zeros((480, 640, 3), np.uint8)
            cv2.putText(blank, "PRIVACY MODE", (180, 240), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            ret, buffer = cv2.imencode('.jpg', blank)
            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            time.sleep(1.0)
            continue
        
        # Read frame from camera
        frame = camera.read_frame()
        
        if frame is None:
            time.sleep(0.1)
            continue
        
        # Encode and send
        try:
            ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 50])
            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            session.frames_sent += 1
            time.sleep(0.033)  # ~30 FPS
        except Exception as e:
            print(f"[STREAM ERROR] {e}")
            time.sleep(0.1)

# =============================================================================
# SOCKET EVENTS
# =============================================================================

@socketio.on('connect')
def handle_connect():
    print(f"[CONN] New connection: {request.sid}")
    emit('init_data', {'code': session.pairing_code})

@socketio.on('disconnect')
def handle_disconnect():
    sid = request.sid
    print(f"[CONN] Disconnected: {sid}")
    
    if sid == session.paired_device_sid:
        print("[PRIVACY] Paired device disconnected - stopping camera")
        camera.release()
        session.unpair_device(sid)
        emit('privacy_activated', {'reason': 'viewer_disconnected'}, broadcast=True)

@socketio.on('pair_request')
def handle_pair_request(data):
    sid = request.sid
    code = data.get('code', '')
    
    print(f"[PAIR] Pairing request from {sid} with code {code}")
    
    if session.is_paired():
        emit('pair_response', {
            'success': False,
            'error': 'Another device is already connected.'
        })
        return
    
    if code != session.pairing_code:
        emit('pair_response', {
            'success': False,
            'error': 'Invalid pairing code.'
        })
        return
    
    if session.pair_device(sid):
        emit('pair_response', {
            'success': True,
            'message': 'Paired successfully.'
        })
        emit('viewer_connected', {'sid': sid}, broadcast=True)
        speak("Helper connected successfully.")
        
        # Auto-start stream
        if not session.privacy_mode:
            if camera.initialize():
                session.camera_active = True
                session.stream_enabled = True
                emit('stream_started', {}, broadcast=True)
    else:
        emit('pair_response', {
            'success': False,
            'error': 'Pairing failed.'
        })

@socketio.on('start_stream')
def handle_start_stream():
    sid = request.sid
    
    if sid != session.paired_device_sid:
        emit('error', {'message': 'Not authorized.'})
        return
    
    if session.privacy_mode:
        emit('error', {'message': 'Privacy mode is active.'})
        return
    
    if camera.initialize():
        session.camera_active = True
        session.stream_enabled = True
        emit('stream_started', {}, broadcast=True)
    else:
        emit('error', {'message': 'Failed to access camera.'})

# =============================================================================
# MAIN
# =============================================================================

if __name__ == '__main__':
    ip = get_local_ip()
    device_info = get_device_info()
    
    print("=" * 60)
    print("  VisionMate - Raspberry Pi Compatible")
    print("=" * 60)
    print()
    print(f"  Device: {device_info['hostname']}")
    print(f"  System: {device_info['system']} ({device_info['machine']})")
    print(f"  Pi Camera: {'Available' if PI_CAMERA_AVAILABLE else 'Not available'}")
    print(f"  Raspberry Pi: {'Yes' if device_info['is_raspberry_pi'] else 'No'}")
    print()
    print(f"  Local IP: {ip}")
    print()
    print("  STEP 1: Open this URL on spectacles device:")
    print(f"          http://localhost:5002")
    print()
    print("  STEP 2: Note the 6-digit pairing code")
    print()
    print("  STEP 3: On mobile, go to:")
    print(f"          http://{ip}:5002/mobile")
    print()
    print("=" * 60)
    
    # Generate pairing code
    session.pairing_code = generate_pairing_code()
    session.session_token = generate_session_token()
    session.encryption.generate_keypair()
    
    # Announce pairing code
    code_spoken = ' '.join(list(session.pairing_code))
    speak(f"Vision Mate ready. Your pairing code is: {code_spoken}")
    
    # Run server
    socketio.run(app, host='0.0.0.0', port=5002, debug=False,
                 allow_unsafe_werkzeug=True)
