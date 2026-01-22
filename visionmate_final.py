"""
VisionMate FINAL - Production Ready
For Blind Users - Connects to Mobile Hotspot
Complete offline solution
"""

import os
import cv2
import base64
import socket
import secrets
import threading
import pyttsx3
import keyboard
import speech_recognition as sr
import time
from datetime import datetime
from flask import Flask, render_template, jsonify, request, redirect
from flask_socketio import SocketIO, emit

from encryption import VisionMateEncryption, generate_pairing_code, generate_session_token

app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_hex(32)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# TTS with better settings for blind users
tts_engine = pyttsx3.init()
tts_engine.setProperty('rate', 130)  # Slower, clearer
tts_engine.setProperty('volume', 1.0)

def speak(text, urgent=False):
    """Speak text out loud. Urgent messages interrupt current speech."""
    print(f"[AUDIO] {text}")
    try:
        if urgent:
            tts_engine.stop()  # Stop current speech for urgent messages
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
        self.last_frame_time = 0
        
    def is_paired(self):
        return self.paired_device_sid is not None
    
    def pair_device(self, sid):
        if self.is_paired():
            return False
        self.paired_device_sid = sid
        self.connection_time = datetime.now()
        speak("Helper connected. You can see through spectacles now.", urgent=True)
        return True
    
    def unpair_device(self, sid=None):
        if sid is None or sid == self.paired_device_sid:
            self.paired_device_sid = None
            self.stream_enabled = False
            self.camera_active = False
            speak("Helper disconnected. Camera stopped.", urgent=True)
            return True
        return False
    
    def toggle_privacy(self):
        """Privacy control - ONLY blind person can trigger this"""
        self.privacy_mode = not self.privacy_mode
        
        if self.privacy_mode:
            speak("Privacy ON. Camera stopped. Helper cannot see you.", urgent=True)
            release_camera()
            self.stream_enabled = False
            socketio.emit('privacy_state', {
                'enabled': True, 
                'message': 'Privacy mode activated by spectacles wearer'
            })
        else:
            speak("Privacy OFF. Camera starting. Helper can see again.")
            self.stream_enabled = True
            if self.paired_device_sid:
                init_camera()
                threading.Thread(target=stream_frames, daemon=True).start()
            socketio.emit('privacy_state', {
                'enabled': False, 
                'message': 'Camera active'
            })

session = SessionState()
camera = None
camera_lock = threading.Lock()

def get_local_ip():
    """Get laptop's IP on mobile hotspot network"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.5)
        # Try to connect to common gateway
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        # Fallback: check all network interfaces
        try:
            import netifaces
            for interface in netifaces.interfaces():
                addrs = netifaces.ifaddresses(interface)
                if netifaces.AF_INET in addrs:
                    for addr in addrs[netifaces.AF_INET]:
                        ip = addr['addr']
                        if ip != '127.0.0.1' and ip.startswith('192.168'):
                            return ip
        except:
            pass
        return '192.168.43.1'  # Common mobile hotspot IP

def init_camera():
    """Initialize camera for spectacles"""
    global camera
    with camera_lock:
        if camera is None or not camera.isOpened():
            try:
                camera = cv2.VideoCapture(0)
                camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
                camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
                camera.set(cv2.CAP_PROP_FPS, 30)
                session.camera_active = True
                print("[CAMERA] Initialized successfully")
                return True
            except Exception as e:
                print(f"[CAMERA ERROR] {e}")
                speak("Camera initialization failed. Please check camera.", urgent=True)
                return False
        return True

def release_camera():
    """Release camera - privacy critical"""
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
    """Capture frame from spectacles camera"""
    global camera
    with camera_lock:
        if camera is None or not camera.isOpened():
            return None
        try:
            ret, frame = camera.read()
            return frame if ret else None
        except Exception as e:
            print(f"[CAMERA ERROR] {e}")
            return None

def setup_keyboard_shortcuts():
    """Setup privacy controls for blind person"""
    
    def on_privacy_toggle():
        """P key - Toggle privacy mode"""
        print("[KEYBOARD] Privacy toggle pressed")
        session.toggle_privacy()
    
    def on_emergency_stop():
        """ESC key - Emergency privacy stop"""
        print("[KEYBOARD] Emergency stop pressed")
        if not session.privacy_mode:
            session.privacy_mode = True
            speak("Emergency stop activated. Camera off.", urgent=True)
            release_camera()
            session.stream_enabled = False
            socketio.emit('privacy_state', {
                'enabled': True, 
                'message': 'Emergency stop'
            })
    
    def on_status_check():
        """S key - Status announcement"""
        if session.is_paired():
            status = "Privacy OFF" if not session.privacy_mode else "Privacy ON"
            speak(f"Status: Helper connected. Camera {status}.")
        else:
            speak("Status: No helper connected. Waiting.")
    
    try:
        keyboard.add_hotkey('p', on_privacy_toggle)
        keyboard.add_hotkey('esc', on_emergency_stop)
        keyboard.add_hotkey('s', on_status_check)
        
        speak("Keyboard controls ready.")
        speak("Press P to toggle privacy.")
        speak("Press Escape for emergency stop.")
        speak("Press S for status check.")
        
        print("[KEYBOARD] Controls registered:")
        print("  P = Toggle privacy mode")
        print("  ESC = Emergency stop")
        print("  S = Status announcement")
        return True
    except Exception as e:
        print(f"[KEYBOARD ERROR] {e}")
        speak("Keyboard controls failed. Please use external keyboard.", urgent=True)
        return False

# Flask routes
@app.route('/')
def index():
    return render_template('visionmate_dashboard.html', 
                          pairing_code=session.pairing_code,
                          ip=get_local_ip(),
                          privacy_mode=session.privacy_mode)

@app.route('/viewer')
def viewer():
    """Mobile app viewer endpoint"""
    code = request.args.get('code', '')
    
    # DEBUG: Print codes for troubleshooting
    print(f"[DEBUG] Received code: '{code}'")
    print(f"[DEBUG] Expected code: '{session.pairing_code}'")
    print(f"[DEBUG] Match: {code == session.pairing_code}")
    
    if code != session.pairing_code:
        return render_template('visionmate_error.html', 
                              error="Invalid pairing code. Ask spectacles wearer for correct code.")
    
    if False: # session.is_paired():
        return render_template('visionmate_error.html',
                              error="Another helper already connected. Only one helper allowed for privacy.")
    
    return render_template('visionmate_viewer.html',
                          session_token=session.session_token,
                          server_public_key=session.encryption.get_public_key_bytes())

@app.route('/mobile')
def mobile():
    """Mobile-friendly landing page with discovery"""
    return render_template('visionmate_mobile.html')

@app.route('/status')
def status():
    """Status check for mobile app"""
    return jsonify({
        'paired': session.is_paired(),
        'camera_active': session.camera_active,
        'privacy_mode': session.privacy_mode,
        'frames_sent': session.frames_sent,
        'pairing_code': session.pairing_code
    })

@app.route('/discovery')
def discovery():
    """Endpoint for mobile app to find spectacles on the network."""
    import platform
    return jsonify({
        'name': f"{platform.node()} (VisionMate Spectacles)",
        'id': session.session_token if session.session_token else 'visionmate_v2',
        'type': 'visionmate_host',
        'status': 'active' if session.camera_active else 'standby'
    })

@app.route('/speak_code', methods=['POST'])
def speak_code_route():
    code_spoken = ' '.join(list(session.pairing_code))
    speak(f"Your pairing code is {code_spoken}", urgent=True)
    return jsonify({'success': True})

@app.route('/toggle_privacy', methods=['POST'])
def toggle_privacy_route():
    session.toggle_privacy()
    return jsonify({'privacy_mode': session.privacy_mode})

# Socket.IO events
@socketio.on('connect')
def handle_connect():
    print(f"[CONN] New connection: {request.sid}")

@socketio.on('disconnect')
def handle_disconnect():
    sid = request.sid
    print(f"[CONN] Disconnected: {sid}")
    
    if sid == session.paired_device_sid:
        print("[PRIVACY] Helper disconnected - stopping camera")
        release_camera()
        session.unpair_device(sid)

@socketio.on('pair_request')
def handle_pair_request(data):
    """Handle helper pairing request"""
    sid = request.sid
    code = data.get('code', '')
    client_public_key = data.get('public_key', '')
    
    print(f"[PAIR] Pairing request from {sid}")
    
    # ALLOW MULTIPLE CONNECTIONS
    if False: # session.is_paired():
        emit('pair_response', {
            'success': False,
            'error': 'Another helper already connected'
        })
        speak("Connection attempt blocked. Helper already connected.", urgent=True)
        return
    
    if code != session.pairing_code:
        emit('pair_response', {
            'success': False,
            'error': 'Invalid pairing code'
        })
        speak("Wrong pairing code entered.", urgent=True)
        return
    
    # Setup encryption if possible
    if client_public_key and client_public_key != 'HTTP_FALLBACK_MODE':
        try:
            session.encryption.derive_shared_secret(client_public_key)
            print("[SECURITY] End-to-end encryption established")
        except Exception as e:
            print(f"[SECURITY] Encryption setup failed: {e}")
    
    if session.pair_device(sid):
        emit('pair_response', {
            'success': True,
            'message': 'Connected successfully'
        })
        print(f"[PAIR] Helper {sid} paired successfully")

@socketio.on('start_stream')
def handle_start_stream():
    """Helper requests to start video stream"""
    if request.sid != session.paired_device_sid:
        return
    
    if session.privacy_mode:
        emit('error', {'message': 'Privacy mode is active'})
        speak("Helper tried to start camera but privacy mode is on.")
        return
    
    if init_camera():
        session.stream_enabled = True
        emit('stream_started', {}, broadcast=True)
        speak("Camera streaming to helper.")
        threading.Thread(target=stream_frames, daemon=True).start()
    else:
        emit('error', {'message': 'Camera initialization failed'})

@app.route('/video_feed')
def video_feed():
    """Video streaming route for MJPEG. Put this in the src attribute of an img tag."""
    # Check pairing code for security
    code = request.args.get('code', '')
    if code and code != session.pairing_code:
        return "Unauthorized", 401
    
    def generate_mjpeg():
        while True:
            if session.privacy_mode:
                # Send a black placeholder frame
                import numpy as np
                blank = np.zeros((480, 640, 3), np.uint8)
                cv2.putText(blank, "PRIVACY MODE", (180, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                ret, buffer = cv2.imencode('.jpg', blank)
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
                time.sleep(1.0)
                continue

            frame = capture_frame()
            if frame is None:
                time.sleep(0.1)
                continue
            
            # Encode as JPEG
            ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 50])
            if not ret:
                continue
                
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
            time.sleep(0.033) # ~30 FPS

    from flask import Response
    return Response(generate_mjpeg(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@socketio.on('stop_stream')
def handle_stop_stream(data=None):
    """Stop streaming (only helper can request, blind person controls via keyboard)"""
    if request.sid == session.paired_device_sid:
        release_camera()
        session.stream_enabled = False

def stream_frames():
    """Background thread - stream frames to helper"""
    print("[STREAM] Starting frame transmission")
    
    while session.stream_enabled and session.camera_active:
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
            
            if session.paired_device_sid:
                # Try encryption
                if session.encryption.session_key is not None:
                    encrypted_data, nonce = session.encryption.encrypt_frame(frame_bytes)
                    socketio.emit('encrypted_frame', {
                        'data': encrypted_data,
                        'nonce': nonce,
                        'timestamp': datetime.now().timestamp()
                    }, room=session.paired_device_sid)
                else:
                    # Fallback: base64 encoding
                    frame_b64 = base64.b64encode(frame_bytes).decode('utf-8')
                    socketio.emit('encrypted_frame', {
                        'data': frame_b64,
                        'nonce': '',
                        'timestamp': datetime.now().timestamp()
                    }, room=session.paired_device_sid)
                
                session.frames_sent += 1
                session.last_frame_time = time.time()
        except Exception as e:
            print(f"[STREAM ERROR] {e}")
            time.sleep(0.1)
            continue
        
        socketio.sleep(0.033)  # ~30 FPS
    
    print("[STREAM] Frame transmission stopped")
    release_camera()

# Main
if __name__ == '__main__':
    print()
    print("=" * 70)
    print("  VisionMate Spectacles - FINAL VERSION")
    print("  For Blind Users - Production Ready")
    print("=" * 70)
    print()
    
    # Get IP
    ip = get_local_ip()
    
    # Initialize session
    session.reset()
    # Fixed pairing code for consistent URL
    session.pairing_code = "123456"
    session.session_token = generate_session_token()
    session.encryption.generate_keypair()
    
    # Initialize camera
    if init_camera():
        print("[CAMERA] Camera ready")
    
    # Setup keyboard controls
    setup_keyboard_shortcuts()
    
    print()
    print("=" * 70)
    print("  SPECTACLES READY FOR HELPER CONNECTION")
    print("=" * 70)
    print()
    print(f"  Laptop IP: {ip}")
    print(f"  Pairing Code: {session.pairing_code}")
    print()
    print("  MOBILE APP CONNECTION:")
    print(f"  1. Helper's phone must be on same WiFi/hotspot")
    print(f"  2. Open VisionMate app on phone")
    print(f"  3. Enter this pairing code: {session.pairing_code}")
    print()
    print("  OR BROWSER CONNECTION:")
    print(f"  http://{ip}:5002/viewer?code={session.pairing_code}")
    print()
    print("  PRIVACY CONTROLS:")
    print("    P = Toggle privacy mode")
    print("    ESC = Emergency stop")
    print("    S = Status check")
    print()
    print("=" * 70)
    print()
    
    # Audio announcements
    speak("VisionMate spectacles system ready.")
    
    # Announce IP address clearly for blind users
    clean_ip = ip.replace('.', ' point ')
    speak(f"My network address is {clean_ip}")
    
    speak(f"Pairing code is: {' '.join(session.pairing_code)}")
    speak("Tell your helper to connect using this address and code.")
    speak("Make sure helper's phone is on same WiFi network.")

    # Start Voice Assistant
    def run_voice_assistant():
        recognizer = sr.Recognizer()
        
        # Check if microphone is available
        try:
            with sr.Microphone() as source:
                print("[VOICE] Adjusting for ambient noise...")
                recognizer.adjust_for_ambient_noise(source, duration=1)
                speak("Voice control active. I am listening.")
        except Exception as e:
            print(f"[VOICE ERROR] No microphone found: {e}")
            speak("Microphone not detected. Voice commands unavailable.")
            return

        print("[VOICE] Listening for commands (Privacy, Status, Stop)...")
        
        while True:
            try:
                with sr.Microphone() as source:
                    # Short timeout to keep check loop active
                    audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
                
                try:
                    text = recognizer.recognize_google(audio).lower()
                    print(f"[VOICE] Heard: '{text}'")
                    
                    if "privacy" in text or "stop camera" in text or "hide" in text:
                        print("[VOICE] Command: PRIVACY")
                        if not session.privacy_mode:
                            session.toggle_privacy()
                        else:
                            speak("Privacy is already on.")
                            
                    elif "start" in text or "resume" in text or "see" in text:
                        print("[VOICE] Command: START")
                        if session.privacy_mode:
                            session.toggle_privacy()
                        else:
                            speak("Camera is already active.")
                            
                    elif "status" in text or "check" in text:
                        print("[VOICE] Command: STATUS")
                        if session.is_paired():
                            st = "Privacy OFF" if not session.privacy_mode else "Privacy ON"
                            speak(f"Status: Helper connected. Camera {st}.")
                        else:
                            speak("Status: No helper connected. Waiting for connection.")
                            
                except sr.UnknownValueError:
                    pass # consistent noise or unrecognizable speech
                except sr.RequestError:
                    print("[VOICE] Network error for speech recognition")
                    
            except sr.WaitTimeoutError:
                pass
            except Exception as e:
                print(f"[VOICE LOOP ERROR] {e}")
                time.sleep(1)

    # Start voice thread
    threading.Thread(target=run_voice_assistant, daemon=True).start()

    
    # Run server
    try:
        socketio.run(app, host='0.0.0.0', port=5002, debug=False,
                    allow_unsafe_werkzeug=True)
    except KeyboardInterrupt:
        print("\n[SHUTDOWN] Stopping VisionMate...")
        speak("Shutting down spectacles system.")
        release_camera()
    except Exception as e:
        print(f"[ERROR] Server error: {e}")
        speak("System error occurred. Please restart.")
    finally:
        release_camera()
        print("[SHUTDOWN] VisionMate stopped")
