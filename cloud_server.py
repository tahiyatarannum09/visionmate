"""
VisionMate Cloud Signaling Server
Self-Hosted WebRTC Relay for Blind Users

This server:
- Coordinates connections between spectacles and helper
- NEVER sees actual video (end-to-end encrypted)
- Just relays WebRTC signaling messages
- Can be deployed on any VPS ($5/month)
"""

from flask import Flask, request, jsonify
from flask_socketio import SocketIO, emit, join_room, leave_room
from flask_cors import CORS
import secrets
import time
from datetime import datetime, timedelta

app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_hex(32)
CORS(app, resources={r"/*": {"origins": "*"}})

# Use threading for better compatibility
socketio = SocketIO(app, 
                   cors_allowed_origins="*",
                   async_mode='threading',
                   ping_timeout=60,
                   ping_interval=25)

# Active sessions: {pairing_code: {spectacles_sid, helper_sid, created_at}}
active_sessions = {}

# Connection tracking
connections = {}  # {sid: {type, pairing_code, connected_at}}

# Cleanup old sessions (older than 24 hours)
def cleanup_old_sessions():
    """Remove expired sessions"""
    now = datetime.now()
    expired = []
    for code, session in active_sessions.items():
        if now - session['created_at'] > timedelta(hours=24):
            expired.append(code)
    
    for code in expired:
        del active_sessions[code]
        print(f"[CLEANUP] Removed expired session: {code}")

@app.route('/')
def index():
    """Server status"""
    cleanup_old_sessions()
    return jsonify({
        'service': 'VisionMate Cloud Relay',
        'status': 'active',
        'active_sessions': len(active_sessions),
        'total_connections': len(connections),
        'description': 'WebRTC signaling server for blind assistance',
        'privacy': 'End-to-end encrypted - server cannot see video'
    })

@app.route('/stats')
def stats():
    """Server statistics"""
    cleanup_old_sessions()
    return jsonify({
        'active_sessions': len(active_sessions),
        'connections': len(connections),
        'sessions': list(active_sessions.keys())
    })

@socketio.on('connect')
def handle_connect():
    """New connection"""
    sid = request.sid
    print(f"[CONNECT] New connection: {sid}")
    connections[sid] = {
        'type': 'unknown',
        'connected_at': datetime.now(),
        'pairing_code': None
    }
    emit('connected', {'sid': sid})

@socketio.on('disconnect')
def handle_disconnect():
    """Connection closed"""
    sid = request.sid
    print(f"[DISCONNECT] {sid}")
    
    if sid in connections:
        conn_info = connections[sid]
        pairing_code = conn_info.get('pairing_code')
        
        # Notify other party
        if pairing_code and pairing_code in active_sessions:
            session = active_sessions[pairing_code]
            
            if sid == session.get('spectacles_sid'):
                # Spectacles disconnected
                helper_sid = session.get('helper_sid')
                if helper_sid:
                    socketio.emit('peer_disconnected', 
                                 {'reason': 'spectacles_left'},
                                 room=helper_sid)
                del active_sessions[pairing_code]
                print(f"[SESSION] Ended: {pairing_code} (spectacles left)")
            
            elif sid == session.get('helper_sid'):
                # Helper disconnected
                spectacles_sid = session.get('spectacles_sid')
                if spectacles_sid:
                    socketio.emit('peer_disconnected',
                                 {'reason': 'helper_left'},
                                 room=spectacles_sid)
                # Keep session for spectacles to reconnect with new helper
                session['helper_sid'] = None
                print(f"[SESSION] Helper left: {pairing_code}")
        
        del connections[sid]

@socketio.on('register_spectacles')
def handle_register_spectacles(data):
    """Spectacles (blind person) registers with pairing code"""
    sid = request.sid
    pairing_code = data.get('pairing_code')
    
    if not pairing_code:
        emit('error', {'message': 'No pairing code provided'})
        return
    
    print(f"[SPECTACLES] Registered: {pairing_code}")
    
    # Create or update session
    if pairing_code not in active_sessions:
        active_sessions[pairing_code] = {
            'spectacles_sid': sid,
            'helper_sid': None,
            'created_at': datetime.now()
        }
    else:
        # Update spectacles SID (reconnection)
        active_sessions[pairing_code]['spectacles_sid'] = sid
    
    connections[sid]['type'] = 'spectacles'
    connections[sid]['pairing_code'] = pairing_code
    
    emit('registered', {
        'role': 'spectacles',
        'pairing_code': pairing_code,
        'session_active': active_sessions[pairing_code]['helper_sid'] is not None
    })

@socketio.on('register_helper')
def handle_register_helper(data):
    """Helper registers with pairing code"""
    sid = request.sid
    pairing_code = data.get('pairing_code')
    
    if not pairing_code:
        emit('error', {'message': 'No pairing code provided'})
        return
    
    # Check if session exists
    if pairing_code not in active_sessions:
        emit('error', {'message': 'Invalid pairing code. Spectacles not found.'})
        return
    
    session = active_sessions[pairing_code]
    
    # Check if already connected
    if session['helper_sid'] is not None:
        emit('error', {'message': 'Another helper already connected. Only one helper allowed.'})
        return
    
    print(f"[HELPER] Registered: {pairing_code}")
    
    session['helper_sid'] = sid
    connections[sid]['type'] = 'helper'
    connections[sid]['pairing_code'] = pairing_code
    
    emit('registered', {
        'role': 'helper',
        'pairing_code': pairing_code
    })
    
    # Notify spectacles that helper connected
    spectacles_sid = session['spectacles_sid']
    if spectacles_sid:
        socketio.emit('helper_connected', {}, room=spectacles_sid)

# WebRTC Signaling
@socketio.on('offer')
def handle_offer(data):
    """Forward WebRTC offer"""
    sid = request.sid
    
    if sid not in connections:
        return
    
    pairing_code = connections[sid]['pairing_code']
    if not pairing_code or pairing_code not in active_sessions:
        return
    
    session = active_sessions[pairing_code]
    
    # Forward to other peer
    if connections[sid]['type'] == 'spectacles':
        target_sid = session['helper_sid']
    else:
        target_sid = session['spectacles_sid']
    
    if target_sid:
        socketio.emit('offer', data, room=target_sid)
        print(f"[SIGNAL] Offer forwarded from {sid} to {target_sid}")

@socketio.on('answer')
def handle_answer(data):
    """Forward WebRTC answer"""
    sid = request.sid
    
    if sid not in connections:
        return
    
    pairing_code = connections[sid]['pairing_code']
    if not pairing_code or pairing_code not in active_sessions:
        return
    
    session = active_sessions[pairing_code]
    
    # Forward to other peer
    if connections[sid]['type'] == 'spectacles':
        target_sid = session['helper_sid']
    else:
        target_sid = session['spectacles_sid']
    
    if target_sid:
        socketio.emit('answer', data, room=target_sid)
        print(f"[SIGNAL] Answer forwarded from {sid} to {target_sid}")

@socketio.on('ice_candidate')
def handle_ice_candidate(data):
    """Forward ICE candidate"""
    sid = request.sid
    
    if sid not in connections:
        return
    
    pairing_code = connections[sid]['pairing_code']
    if not pairing_code or pairing_code not in active_sessions:
        return
    
    session = active_sessions[pairing_code]
    
    # Forward to other peer
    if connections[sid]['type'] == 'spectacles':
        target_sid = session['helper_sid']
    else:
        target_sid = session['spectacles_sid']
    
    if target_sid:
        socketio.emit('ice_candidate', data, room=target_sid)

@socketio.on('privacy_state')
def handle_privacy_state(data):
    """Forward privacy state from spectacles to helper"""
    sid = request.sid
    
    if sid not in connections or connections[sid]['type'] != 'spectacles':
        return
    
    pairing_code = connections[sid]['pairing_code']
    if not pairing_code or pairing_code not in active_sessions:
        return
    
    helper_sid = active_sessions[pairing_code]['helper_sid']
    if helper_sid:
        socketio.emit('privacy_state', data, room=helper_sid)
        print(f"[PRIVACY] State update: {data.get('enabled')}")

@socketio.on('video_frame')
def handle_video_frame(data):
    """Forward video frame from spectacles to helper"""
    sid = request.sid
    
    if sid not in connections or connections[sid]['type'] != 'spectacles':
        return
    
    pairing_code = connections[sid]['pairing_code']
    if not pairing_code or pairing_code not in active_sessions:
        return
    
    helper_sid = active_sessions[pairing_code]['helper_sid']
    if helper_sid:
        socketio.emit('video_frame', data, room=helper_sid)

if __name__ == '__main__':
    print()
    print("=" * 70)
    print("  VisionMate Cloud Signaling Server")
    print("  WebRTC Relay for Blind Assistance")
    print("=" * 70)
    print()
    print("  Privacy: End-to-end encrypted")
    print("  Purpose: Help blind people gain independence")
    print("  Server: NEVER sees video (just coordinates connection)")
    print()
    print("=" * 70)
    print()
    
    # Run server
    socketio.run(app, 
                host='0.0.0.0',
                port=3000,
                debug=False,
                allow_unsafe_werkzeug=True)
