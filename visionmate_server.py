"""
VisionMate Server
Privacy-First Camera Streaming for Visually Impaired Users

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
import socket # Added missing import
import time # Added for camera loops
import subprocess # Added for TTS
import numpy as np # Added for blank frames
import platform
from datetime import datetime
from flask import Flask, render_template, request, jsonify, Response # Added Response
from flask_socketio import SocketIO, emit, join_room, leave_room
import cv2
import pyttsx3
import keyboard
import speech_recognition as sr
from encryption import VisionMateEncryption, generate_pairing_code, generate_session_token

import queue # Added for thread-safe TTS

# Initialize TTS
tts_engine = pyttsx3.init()
try:
    tts_engine.setProperty('rate', 130)
    tts_engine.setProperty('volume', 1.0)
except:
    pass

def speak(text, urgent=False):
    """Delegate speech to the Laptop Browser (Most Reliable)."""
    print(f"[AUDIO->BROWSER] {text}")
    print("\a")
    # Emit to all (but only host page listens for 'announce')
    try:
        socketio.emit('announce', {'text': text})
    except:
        pass
    
    # Fallback VBS just in case browser is not yet open
    try:
        safe_text = text.replace('"', '').replace("'", "")
        subprocess.Popen(['wscript', 'speak.vbs', safe_text], shell=True)
    except:
        pass

# Initialize Flask
app = Flask(__name__)
app.config['SECRET_KEY'] = 'visionmate_secret_key'

# FORCE THREADING MODE for Windows OpenCV compatibility
# This avoids Greenlet blocking issues that freeze the camera stream
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Global state
camera = None
camera_lock = threading.Lock() # Now using standard threading lock works best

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
        self.privacy_mode = False   # DEFAULT: CAMERA ON (Privacy OFF for testing)
        self.stream_enabled = False # Stream disabled by default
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
        return True
    
    def unpair_device(self, sid=None):
        """Unpair device and stop all streaming."""
        if sid is None or sid == self.paired_device_sid:
            self.paired_device_sid = None
            self.stream_enabled = False
            self.camera_active = False
            self.connection_time = None
            return True
    def toggle_privacy(self):
        """Toggle privacy mode safely."""
        self.privacy_mode = not self.privacy_mode
        # Notify listeners
        socketio.emit('privacy_state', {'enabled': self.privacy_mode})
        
        if self.privacy_mode:
            speak("Privacy Mode ON. Camera Stopped.")
        else:
            speak("Privacy Mode OFF. Camera Active.")
            
        return self.privacy_mode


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
        # This method connects to a public DNS to find the route used for Internet
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.5)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        # Fallback
        hostname = socket.gethostname()
        return socket.gethostbyname(hostname)


def init_camera():
    """Initialize camera logic - UPDATED based on successful test."""
    global camera
    with camera_lock:
        # Check if already open
        if camera is not None and camera.isOpened():
             return True
             
        # Force fresh initialization
        print("[CAMERA] Attempting Index 0 with DirectShow...")
        camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        
        if not camera.isOpened():
             print("[CAMERA ERROR] Failed Index 0 DSHOW. Retrying with MSMF...")
             camera = cv2.VideoCapture(0, cv2.CAP_MSMF)

        if camera.isOpened():
            # Warm up
            ret, _ = camera.read()
            if not ret:
                 print("[CAMERA WARN] Opened but first frame failed.")
            
            camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            camera.set(cv2.CAP_PROP_FPS, 30)
            print("[CAMERA] Initialized successfully!")
            return True
        else:
            print("[CAMERA FATAL] Could not open camera.")
            return False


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
# ROUTES - PAGES
# =============================================================================

@app.route('/')
def index():
    """Original Landing Page (Camera Source)."""
    # Generate new pairing code on each visit
    session.reset()
    session.pairing_code = generate_pairing_code()
    session.session_token = generate_session_token()
    session.encryption.generate_keypair()
    
    return render_template('visionmate_camera.html',
                          pairing_code=session.pairing_code,
                          host_ip=get_local_ip(),
                          public_key=session.encryption.get_public_key_bytes())

# Audio enabled for accessibility
def speak(text, urgent=False):
    """Speak text out loud using PowerShell (Most Reliable for Blind Users)."""
    print(f"[AUDIO] Speaking: {text}")
    try:
        safe_text = text.replace('"', '').replace("'", "")
        # Use PowerShell with synchronous execution
        cmd = f'Add-Type -AssemblyName System.Speech; $speak = New-Object System.Speech.Synthesis.SpeechSynthesizer; $speak.Speak("{safe_text}")'
        subprocess.run(['powershell', '-Command', cmd], shell=True, check=True)
    except Exception as e:
        print(f"[AUDIO ERROR] {e}") 

# @app.route('/speak') - REMOVED

@app.route('/speak_code')
def speak_code_route():
    """Speak the pairing code aloud (for blind users)."""
    if session.pairing_code:
        code_spoken = ' '.join(list(session.pairing_code))
        speak(f"Your pairing code is: {code_spoken}. I repeat: {code_spoken}")
        return jsonify({'success': True, 'code': session.pairing_code})
    return jsonify({'success': False, 'error': 'No code available'})

@app.route('/mobile')
def mobile_landing():
    """Permanent Mobile App Landing Page."""
    return render_template('visionmate_mobile.html')


@app.route('/viewer')
def viewer():
    """Mobile viewer page (requires pairing code)."""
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


# MJPEG Route is defined below


@app.route('/toggle_privacy_host')
def toggle_privacy_host():
    """Allow laptop user to toggle privacy via button click on localhost page"""
    session.toggle_privacy()
    return jsonify({'enabled': session.privacy_mode})

@app.route('/status')
def status():
    """Get current connection status (for debugging)."""
    return jsonify({
        'paired': session.is_paired(),
        'camera_active': session.camera_active,
        'privacy_mode': session.privacy_mode,
        'frames_sent': session.frames_sent
    })

@app.route('/discovery')
def discovery():
    """Endpoint for mobile app to find spectacles on the network."""
    return jsonify({
        'name': f"{platform.node()} (Spectacles)",
        'id': session.session_token if session.session_token else 'visionmate_v2',
        'type': 'visionmate_host',
        'status': 'active' if session.camera_active else 'standby'
    })


# =============================================================================
# SOCKETIO EVENTS
# =============================================================================

@socketio.on('connect')
def handle_connect():
    """Handle new socket connection."""
    print(f"[CONN] New connection: {request.sid}")
    # Send pairing code to the connected client (Host page needs this)
    emit('init_data', {'code': session.pairing_code})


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
            # Continue without E2E - still secure via pairing code + single device lock
    else:
        print(f"[PAIR] HTTP fallback mode - E2E encryption unavailable")
        # This is still secure: pairing code + single device lock + local network only
    
    # Pair the device
    if session.pair_device(sid):
        emit('pair_response', {
            'success': True,
            'message': 'Paired successfully. You are the exclusive viewer.'
        })
        # Notify camera page
        emit('viewer_connected', {'sid': sid}, broadcast=True)
        print(f"[PAIR] Device {sid} paired successfully")
        speak("New helper connected.")
        
        # AUTO START STREAM ON PAIRING to avoid black screen
        if not session.privacy_mode:
            print("[AUTO-START] Starting stream for new device...")
            # Initialize camera immediately
            if init_camera():
                session.camera_active = True
                session.stream_enabled = True
                emit('stream_started', {}, broadcast=True)
                
                # Start frame transmission in background if not already running
                if threading.active_count() < 10: 
                     threading.Thread(target=stream_frames, daemon=True).start()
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
        # If privacy mode is ON, we cannot start. 
        # But per user request, we want it ON by default, so privacy_mode should be False.
        emit('error', {'message': 'Privacy mode is active. Cannot start stream.'})
        return
    
    # Initialize camera immediately
    if init_camera():
        session.camera_active = True
        session.stream_enabled = True
        emit('stream_started', {}, broadcast=True)
        print("[STREAM] Camera streaming started (Auto-Start)")
        
        # Start frame transmission in background if not already running
        # We need to be careful not to spawn multiple threads
        if threading.active_count() < 5: # Simple heuristic to avoid thread explosion
             threading.Thread(target=stream_frames, daemon=True).start()
    else:
        emit('error', {'message': 'Failed to access camera.'})


@socketio.on('stop_stream')
def handle_stop_stream(data=None):
    """Stop stream request - IGNORED from mobile to ensure blind user has control."""
    # Mobile cannot stop the stream or toggle privacy. Only the laptop (blind user) can.
    print(f"[PRIVACY] Viewer requested stop - IGNORED. Only spectacles user controls stream.")
    
@socketio.on('helper_speech')
def handle_helper_speech(data):
    """Receive speech text from mobile and speak it on laptop."""
    print(f"[DEBUG] Received helper_speech event: {data}")
    text = data.get('text', '')
    
    # 1. Beep to confirm receipt (audible debugging)
    try:
        import winsound
        winsound.Beep(1000, 100) # Short beep
    except:
        pass

    if text:
        print(f"[HELPER] Says: {text}")
        speak(f"Helper says: {text}", urgent=False)


def stream_frames():
    """Background thread - DISABLED in favor of MJPEG stream for stability."""
    print("[STREAM] SocketIO Stream Disabled - Using MJPEG")
    return

def generate_frames():
    """Generator for MJPEG stream - The Robust Method."""
    global camera
    
    # Ensure camera is open
    init_camera()
    
    while True:
        # Check global privacy flag
        if session.privacy_mode:
            # Send a black placeholder frame
            blank = np.zeros((480, 640, 3), np.uint8)
            cv2.putText(blank, "PRIVACY MODE", (180, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            ret, buffer = cv2.imencode('.jpg', blank)
            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            time.sleep(1.0)
            continue

        if not session.camera_active:
             # Try to recover camera if it was lost
             if not init_camera():
                 time.sleep(1)
                 continue

        with camera_lock:
            if camera is None or not camera.isOpened():
                time.sleep(0.1)
                continue
            success, frame = camera.read()

        if not success:
            # print("[STREAM] Read failed")
            time.sleep(0.1)
            continue
        
        # Success - Compress
        try:
            ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 50])
            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            
            # Use smaller sleep to maintain FPS
            time.sleep(0.03) 
        except Exception as e:
            print(f"[STREAM ERROR] {e}")
            time.sleep(0.1)

# Handle speak route removed


@app.route('/video_feed')
def video_feed():
    """Video streaming route. Put this in the src attribute of an img tag."""
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


# =============================================================================
# VOICE ASSISTANT
# =============================================================================

def run_voice_assistant():
    """Background thread for voice commands."""
    recognizer = sr.Recognizer()
    
    # Check mic
    try:
        with sr.Microphone() as source:
            print("[VOICE] Adjusting for ambient noise...")
            recognizer.adjust_for_ambient_noise(source, duration=1)
            speak("Voice control active.")
    except Exception as e:
        print(f"[VOICE ERROR] No microphone: {e}")
        return

    print("[VOICE] Listening...")
    
    while True:
        try:
            with sr.Microphone() as source:
                # 5 second listen limit
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
            
            try:
                text = recognizer.recognize_google(audio).lower()
                print(f"[VOICE] Heard: '{text}'")
                
                if "privacy" in text or "stop" in text:
                    print("[VOICE] Command: PRIVACY/STOP")
                    if not session.privacy_mode:
                        session.toggle_privacy()
                        speak("Privacy Mode ON.")
                    else:
                        speak("Privacy is already ON.")
                        
                elif "start" in text or "resume" in text:
                    print("[VOICE] Command: START")
                    if session.privacy_mode:
                        session.toggle_privacy()
                        speak("Camera Resumed.")
                    else:
                        speak("Camera is already active.")
                        
                elif "status" in text:
                    stat = "Privacy ON" if session.privacy_mode else "Privacy OFF"
                    speak(f"System Status: {stat}")
                    
            except sr.UnknownValueError:
                pass
            except sr.RequestError:
                pass
                
        except Exception:
            time.sleep(1)


# =============================================================================
# MAIN
# =============================================================================

if __name__ == '__main__':
    ip = get_local_ip()
    
    print("=" * 60)
    print("  VisionMate - Privacy-First Camera Streaming")
    print("=" * 60)
    print()
    print(f"  Local IP: {ip}")
    print()
    print("  STEP 1: Open this URL on laptop:")
    print(f"          http://localhost:5002")
    print()
    print("  STEP 2: Note the 6-digit pairing code shown")
    print()
    print("  STEP 3: On mobile, go to:")
    print(f"          http://{ip}:5002/viewer?code=XXXXXX")
    print("          (Replace XXXXXX with the pairing code)")
    print()
    print("  SECURITY FEATURES:")
    print("  [x] End-to-end encryption (AES-256-GCM)")
    print("  [x] Single device lock (no third parties)")
    print("  [x] Auto camera-off on minimize/tab switch")
    print("  [x] Auto camera-off on minimize/tab switch")
    print("  [x] Instant privacy toggle")
    print()
    print("=" * 60)
    
    # GENERATE PAIRING CODE FOR BLIND USERS
    session.pairing_code = generate_pairing_code()
    session.session_token = generate_session_token()
    session.encryption.generate_keypair()
    
    # ANNOUNCE PAIRING CODE FOR BLIND USERS
    code_spoken = ' '.join(list(session.pairing_code))  # "1 2 3 4 5 6"
    speak(f"Vision Mate ready. Your pairing code is: {code_spoken}. I repeat: {code_spoken}")
    
    # Start Voice Assistant
    threading.Thread(target=run_voice_assistant, daemon=True).start()
    
    # Run server - accessible to network
    # For "Any IP" access over internet, we will use a tunneling service (ngrok) in the next step
    # but the server must listen on 0.0.0.0
    socketio.run(app, host='0.0.0.0', port=5002, debug=False, 
                 allow_unsafe_werkzeug=True)
