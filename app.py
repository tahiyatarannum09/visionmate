import os
import secrets

from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_socketio import SocketIO, emit, join_room, leave_room
import socket

# Initialize Flask App
app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_hex(16)

# Initialize SocketIO
# Using eventlet for better performance with many concurrent connections
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Store active sessions and device roles
# Structure: { room_id: { 'mobile': sid, 'viewers': [sid1, sid2], 'frames': [] } }
SESSIONS = {}

def get_local_ip():
    """Detects the local IP address of the machine."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.5)
        s.connect(('10.255.255.255', 1))
        IP = s.getsockname()[0]
        s.close()
        return IP
    except Exception:
        return '127.0.0.1'

@app.route('/')
def index():
    """Landing page to choose role or scan QR."""
    return render_template('landing.html', host_ip=get_local_ip())

@app.route('/create_session')
def create_session():
    """Generates a new session and returns the QR code URL."""
    session_id = str(secrets.randbelow(1000000)).zfill(6)
    SESSIONS[session_id] = {'mobile': None, 'viewers': [], 'history': []}
    return jsonify({
        'session_id': session_id,
        'mobile_url': f"https://{get_local_ip()}:5050/mobile/{session_id}",
        'viewer_url': f"https://{get_local_ip()}:5050/viewer/{session_id}"
    })

@app.route('/mobile/<session_id>')
def mobile_client(session_id):
    """Mobile Camera Client Interface."""
    return render_template('mobile.html', session_id=session_id)

@app.route('/viewer/<session_id>')
def viewer_client(session_id):
    """Laptop Viewer/Editor Interface."""
    return render_template('viewer.html', session_id=session_id)

# File Transfer Config
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/files')
def files_hub():
    """File Transfer Interface."""
    return render_template('files.html', host_ip=get_local_ip())

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if file:
        filename = file.filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        # Notify room members (assuming a default room or session logic later)
        return jsonify({'success': True, 'filename': filename})

@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/list_files')
def list_files():
    files = os.listdir(app.config['UPLOAD_FOLDER'])
    return jsonify({'files': files})

# --- SocketIO Events ---

@socketio.on('join')
def on_join(data):
    role = data.get('role')
    room = data.get('room')
    sid = request.sid
    
    if room not in SESSIONS:
        SESSIONS[room] = {'mobile': None, 'viewers': [], 'history': []}
        
    join_room(room)
    
    if role == 'mobile':
        SESSIONS[room]['mobile'] = sid
        print(f"Mobile source connected to room {room}")
    elif role == 'viewer':
        SESSIONS[room]['viewers'].append(sid)
        print(f"Viewer connected to room {room}")
        
    # Notify others so they can initiate WebRTC
    emit('user_joined', {'role': role, 'sid': sid}, room=room, include_self=False)

    # Allow joiner to know about existing peers
    emit('room_info', {
        'mobile': SESSIONS[room]['mobile'], 
        'viewers': SESSIONS[room]['viewers']
    }, room=sid)

@socketio.on('signal')
def handle_signal(data):
    """
    Relays WebRTC signaling data:
    - target: sid of the recipient
    - type: 'offer', 'answer', 'candidate'
    - payload: the actual SDP or ICE candidate
    """
    target = data.get('target')
    if target:
        emit('signal', {
            'sender': request.sid,
            'type': data.get('type'),
            'payload': data.get('payload')
        }, room=target)

@socketio.on('video_frame')
def handle_video_frame(data):
    pass # Legacy method disabled

@socketio.on('annotation_event')
def handle_annotation(data):
    room = data.get('room')
    emit('sync_annotation', data, room=room, include_self=False)

@socketio.on('disconnect')
def on_disconnect():
    sid = request.sid
    print(f"Device disconnected: {sid}")
    # Find room and notify
    for room_id, session in SESSIONS.items():
        if sid == session['mobile'] or sid in session['viewers']:
            if sid in session['viewers']:
                session['viewers'].remove(sid)
            emit('user_left', {'sid': sid}, room=room_id)
            break

if __name__ == '__main__':
    host_ip = get_local_ip()
    print(f" -> Server running at http://{host_ip}:5000")
    print(f" -> Async Mode: {socketio.async_mode}")
    print(f" -> Async Mode: {socketio.async_mode}")
    socketio.run(app, host='0.0.0.0', port=5050, debug=False, allow_unsafe_werkzeug=True, ssl_context='adhoc')
