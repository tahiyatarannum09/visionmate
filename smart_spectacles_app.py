from flask import Flask, render_template, Response
from flask_socketio import SocketIO, emit
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'smart_spectacles_2026'
socketio = SocketIO(app, cors_allowed_origins="*")

# Store active streams
active_streams = {}

@app.route('/')
def index():
    """Main page - Choose to be Broadcaster or Viewer"""
    return render_template('spectacle_index.html')

@app.route('/broadcast')
def broadcast():
    """Broadcaster page - Stream your camera"""
    return render_template('spectacle_broadcast.html')

@app.route('/viewer')
def viewer():
    """Viewer page - Watch the stream"""
    return render_template('spectacle_viewer.html')

@socketio.on('connect')
def handle_connect():
    print(f'Client connected: {datetime.now()}')
    emit('status', {'message': 'Connected to server'})

@socketio.on('disconnect')
def handle_disconnect():
    print(f'Client disconnected: {datetime.now()}')

@socketio.on('stream_frame')
def handle_stream_frame(data):
    """Receive frame from broadcaster and send to all viewers"""
    # Broadcast the frame to all connected viewers
    emit('receive_frame', data, broadcast=True, include_self=False)

@socketio.on('led_toggle')
def handle_led_toggle(data):
    """Handle LED toggle command"""
    emit('led_command', data, broadcast=True)
    print(f"LED toggled: {data['state']}")

if __name__ == '__main__':
    print("=" * 60)
    print("Smart Spectacles Server Starting...")
    print("=" * 60)
    print("Broadcaster URL: http://localhost:5000/broadcast")
    print("Viewer URL:      http://localhost:5000/viewer")
    print("=" * 60)
    socketio.run(app, host='0.0.0.0', port=5000, debug=True, allow_unsafe_werkzeug=True)
