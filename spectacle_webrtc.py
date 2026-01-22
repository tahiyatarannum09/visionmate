from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit
import socket
import qrcode
from io import BytesIO
import base64

app = Flask(__name__)
app.config['SECRET_KEY'] = 'spectacle_webrtc_2026'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

def get_local_ip():
    """Get the local IP address"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.5)
        s.connect(('10.255.255.255', 1))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return '127.0.0.1'

@app.route('/')
def index():
    """Landing page with broadcaster and viewer options"""
    ip = get_local_ip()
    return render_template('spectacle_webrtc_index.html', ip=ip)

@app.route('/broadcast')
def broadcast():
    """Laptop broadcaster - sends camera feed"""
    return render_template('spectacle_webrtc_broadcast.html')

@app.route('/viewer')
def viewer():
    """Mobile/laptop viewer - receives camera feed"""
    return render_template('spectacle_webrtc_viewer.html')

@app.route('/qr')
def generate_qr():
    """Generate QR code for viewer URL"""
    ip = get_local_ip()
    viewer_url = f"http://{ip}:5000/viewer"
    
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(viewer_url)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    img_str = base64.b64encode(buffer.getvalue()).decode()
    
    return jsonify({
        'qr_code': f"data:image/png;base64,{img_str}",
        'viewer_url': viewer_url
    })

# WebRTC Signaling
@socketio.on('connect')
def handle_connect():
    print(f'Client connected: {id}')
    emit('connected', {'status': 'Connected to signaling server'})

@socketio.on('offer')
def handle_offer(data):
    """Relay WebRTC offer from broadcaster to viewers"""
    emit('offer', data, broadcast=True, include_self=False)

@socketio.on('answer')
def handle_answer(data):
    """Relay WebRTC answer from viewer to broadcaster"""
    emit('answer', data, broadcast=True, include_self=False)

@socketio.on('ice-candidate')
def handle_ice_candidate(data):
    """Relay ICE candidates between peers"""
    emit('ice-candidate', data, broadcast=True, include_self=False)

@socketio.on('disconnect')
def handle_disconnect():
    print(f'Client disconnected')

if __name__ == '__main__':
    ip = get_local_ip()
    print("=" * 70)
    print("🎥 SPECTACLE WEBRTC STREAMING SERVER")
    print("=" * 70)
    print(f"\n📡 Broadcaster (Laptop):  http://{ip}:5000/broadcast")
    print(f"📱 Viewer (Mobile):       http://{ip}:5000/viewer")
    print(f"🏠 Landing Page:          http://{ip}:5000")
    print("\n" + "=" * 70)
    print("Starting server...\n")
    
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)
