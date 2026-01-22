from flask import Flask, Response, render_template_string, send_file, jsonify, request
import cv2
import socket
import numpy as np
from datetime import datetime
import os
import base64
from io import BytesIO
from PIL import Image, ImageEnhance

app = Flask(__name__)

# Global variables
camera = cv2.VideoCapture(0)
current_filter = 'none'
recording = False
video_writer = None
frame_count = 0
total_bandwidth = 0

# Create directories
os.makedirs('snapshots', exist_ok=True)
os.makedirs('recordings', exist_ok=True)

def get_wifi_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "localhost"

def apply_filter(frame, filter_type):
    """Apply visual filters to frame"""
    if filter_type == 'grayscale':
        return cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    elif filter_type == 'sepia':
        kernel = np.array([[0.272, 0.534, 0.131],
                          [0.349, 0.686, 0.168],
                          [0.393, 0.769, 0.189]])
        return cv2.transform(frame, kernel)
    elif filter_type == 'blur':
        return cv2.GaussianBlur(frame, (15, 15), 0)
    elif filter_type == 'edge':
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        return cv2.Canny(gray, 50, 150)
    elif filter_type == 'invert':
        return cv2.bitwise_not(frame)
    else:
        return frame

def generate_frames():
    """Generate video frames with filters"""
    global frame_count, total_bandwidth, current_filter
    
    while True:
        success, frame = camera.read ()
        if not success:
            break
        
        # Apply filter
        filtered_frame = apply_filter(frame, current_filter)
        
        # Ensure frame is in correct format
        if len(filtered_frame.shape) == 2:
            filtered_frame = cv2.cvtColor(filtered_frame, cv2.COLOR_GRAY2BGR)
        
        # Add overlay info
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(filtered_frame, f"LIVE | {timestamp}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.putText(filtered_frame, f"Filter: {current_filter.upper()}", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Encode frame
        ret, buffer = cv2.imencode('.jpg', filtered_frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        frame_bytes = buffer.tobytes()
        
        frame_count += 1
        total_bandwidth += len(frame_bytes)
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route('/')
def index():
    ip = get_wifi_ip()
    html = '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Smart Spectacles Pro</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap" rel="stylesheet">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Inter', sans-serif;
            background: linear-gradient(135deg, #0a0e27 0%, #1a1f3a 50%, #0f1428 100%);
            color: #fff;
            min-height: 100vh;
            padding: 20px;
            overflow-x: hidden;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        
        /* Premium Header */
        .header {
            background: rgba(26, 31, 58, 0.6);
            backdrop-filter: blur(20px);
            border: 1px solid rgba(0, 212, 255, 0.2);
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 30px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        }
        
        h1 {
            font-size: 42px;
            font-weight: 700;
            background: linear-gradient(135deg, #00d4ff 0%, #00ff88 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 10px;
        }
        
        .subtitle {
            color: #888;
            font-size: 16px;
            font-weight: 300;
        }
        
        .live-indicator {
            display: inline-flex;
            align-items: center;
            gap: 10px;
            background: rgba(244, 67, 54, 0.2);
            border: 1px solid rgba(244, 67, 54, 0.5);
            padding: 8px 16px;
            border-radius: 20px;
            margin-top: 15px;
        }
        
        .pulse-dot {
            width: 12px;
            height: 12px;
            background: #f44336;
            border-radius: 50%;
            animation: pulse 2s ease-in-out infinite;
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; transform: scale(1); }
            50% { opacity: 0.6; transform: scale(1.2); }
        }
        
        /* Grid Layout */
        .grid {
            display: grid;
            grid-template-columns: 2fr 1fr;
            gap: 30px;
            margin-bottom: 30px;
        }
        
        /* Video Container */
        .video-card {
            background: rgba(0, 0, 0, 0.5);
            border: 1px solid rgba(0, 212, 255, 0.3);
            border-radius: 20px;
            overflow: hidden;
            position: relative;
        }
        
        .video-wrapper {
            position: relative;
            width: 100%;
            padding-top: 56.25%; /* 16:9 ratio */
        }
        
        .video-stream {
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            object-fit: cover;
        }
        
        /* Stats Dashboard */
        .stats-panel {
            background: rgba(26, 31, 58, 0.6);
            backdrop-filter: blur(20px);
            border: 1px solid rgba(0, 212, 255, 0.2);
            border-radius: 20px;
            padding: 25px;
        }
        
        .stat-card {
            background: rgba(0, 212, 255, 0.1);
            border: 1px solid rgba(0, 212, 255, 0.3);
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 15px;
            transition: all 0.3s ease;
        }
        
        .stat-card:hover {
            background: rgba(0, 212, 255, 0.2);
            transform: translateY(-2px);
        }
        
        .stat-label {
            font-size: 12px;
            color: #888;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 8px;
        }
        
        .stat-value {
            font-size: 32px;
            font-weight: 700;
            background: linear-gradient(135deg, #00d4ff 0%, #00ff88 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        /* Control Panel */
        .controls {
            background: rgba(26, 31, 58, 0.6);
            backdrop-filter: blur(20px);
            border: 1px solid rgba(0, 212, 255, 0.2);
            border-radius: 20px;
            padding: 25px;
        }
        
        .control-section {
            margin-bottom: 25px;
        }
        
        .control-section h3 {
            font-size: 14px;
            color: #00d4ff;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 15px;
        }
        
        .button-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 10px;
        }
        
        .btn {
            padding: 12px 20px;
            border: none;
            border-radius: 10px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .btn-primary {
            background: linear-gradient(135deg, #00d4ff 0%, #00ff88 100%);
            color: #0a0e27;
        }
        
        .btn-secondary {
            background: rgba(255, 255, 255, 0.1);
            color: #fff;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }
        
        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(0, 212, 255, 0.3);
        }
        
        .btn.active {
            background: #00d4ff;
            box-shadow: 0 0 20px rgba(0, 212, 255, 0.5);
        }
        
        /* Info Panel */
        .info-panel {
            background: linear-gradient(135deg, rgba(0, 212, 255, 0.1) 0%, rgba(0, 255, 136, 0.1) 100%);
            border: 1px solid rgba(0, 212, 255, 0.3);
            border-radius: 15px;
            padding: 20px;
            margin-top: 20px;
        }
        
        .info-panel h4 {
            color: #00d4ff;
            margin-bottom: 10px;
        }
        
        .mobile-url {
            background: rgba(0, 0, 0, 0.3);
            padding: 15px;
            border-radius: 10px;
            font-family: 'Courier New', monospace;
            color: #00ff88;
            font-size: 18px;
            text-align: center;
            margin-top: 10px;
        }
        
        @media (max-width: 1024px) {
            .grid {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Smart Spectacles Pro</h1>
            <div class="subtitle">Premium Real-Time Video Streaming System</div>
            <div class="live-indicator">
                <div class="pulse-dot"></div>
                <span>STREAMING LIVE</span>
            </div>
        </div>
        
        <div class="grid">
            <div>
                <div class="video-card">
                    <div class="video-wrapper">
                        <img class="video-stream" src="/video_feed" alt="Live Stream">
                    </div>
                </div>
                
                <div class="controls">
                    <div class="control-section">
                        <h3>Visual Filters</h3>
                        <div class="button-grid">
                            <button class="btn btn-secondary" onclick="setFilter('none')">Normal</button>
                            <button class="btn btn-secondary" onclick="setFilter('grayscale')">B&W</button>
                            <button class="btn btn-secondary" onclick="setFilter('sepia')">Sepia</button>
                            <button class="btn btn-secondary" onclick="setFilter('blur')">Blur</button>
                            <button class="btn btn-secondary" onclick="setFilter('edge')">Edge</button>
                            <button class="btn btn-secondary" onclick="setFilter('invert')">Invert</button>
                        </div>
                    </div>
                    
                    <div class="control-section">
                        <h3>Quick Actions</h3>
                        <div class="button-grid">
                            <button class="btn btn-primary" onclick="takeSnapshot()">📸 Snapshot</button>
                            <button class="btn btn-primary" onclick="downloadStream()">💾 Save</button>
                            <button class="btn btn-primary" onclick="toggleFullscreen()">⛶ Fullscreen</button>
                        </div>
                    </div>
                </div>
            </div>
            
            <div>
                <div class="stats-panel">
                    <h3 style="margin-bottom: 20px;">Live Statistics</h3>
                    <div class="stat-card">
                        <div class="stat-label">Frame Rate</div>
                        <div class="stat-value" id="fps">--</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">Bandwidth</div>
                        <div class="stat-value" id="bandwidth">--</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">Quality</div>
                        <div class="stat-value" id="quality">HD</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">Uptime</div>
                        <div class="stat-value" id="uptime">00:00</div>
                    </div>
                </div>
                
                <div class="info-panel">
                    <h4>📱 Mobile Access</h4>
                    <p style="color: #aaa; font-size: 14px;">Scan or type this URL on your mobile:</p>
                    <div class="mobile-url">http://''' + ip + ''':5001</div>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        let startTime = new Date();
        let frameCount = 0;
        
        function setFilter(filter) {
            fetch(`/set_filter?filter=${filter}`)
                .then(response => response.json())
                .then(data => {
                    document.querySelectorAll('.button-grid .btn').forEach(btn => {
                        btn.classList.remove('active');
                    });
                    event.target.classList.add('active');
                });
        }
        
        function takeSnapshot() {
            fetch('/snapshot')
                .then(response => response.blob())
                .then(blob => {
                    const url = URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = `snapshot_${Date.now()}.jpg`;
                    a.click();
                });
        }
        
        function downloadStream() {
            const videoImg = document.querySelector('.video-stream');
            fetch(videoImg.src)
                .then(response => response.blob())
                .then(blob => {
                    const url = URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = `stream_${Date.now()}.jpg`;
                    a.click();
                });
        }
        
        function toggleFullscreen() {
            const video = document.querySelector('.video-card');
            if (document.fullscreenElement) {
                document.exitFullscreen();
            } else {
                video.requestFullscreen();
            }
        }
        
        // Update stats
        setInterval(() => {
            fetch('/stats')
                .then(response => response.json())
                .then(data => {
                    document.getElementById('fps').textContent = data.fps;
                    document.getElementById('bandwidth').textContent = data.bandwidth;
                });
        }, 1000);
        
        // Update uptime
        setInterval(() => {
            const elapsed = Math.floor((new Date() - startTime) / 1000);
            const mins = Math.floor(elapsed / 60);
            const secs = elapsed % 60;
            document.getElementById('uptime').textContent = 
                `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
        }, 1000);
    </script>
</body>
</html>
    '''
    return render_template_string(html)

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/set_filter')
def set_filter():
    global current_filter
    current_filter = request.args.get('filter', 'none')
    return jsonify({'status': 'success', 'filter': current_filter})

@app.route('/snapshot')
def snapshot():
    success, frame = camera.read()
    if success:
        filtered_frame = apply_filter(frame, current_filter)
        if len(filtered_frame.shape) == 2:
            filtered_frame = cv2.cvtColor(filtered_frame, cv2.COLOR_GRAY2BGR)
        
        _, buffer = cv2.imencode('.jpg', filtered_frame)
        return Response(buffer.tobytes(), mimetype='image/jpeg')
    return "Error", 500

@app.route('/stats')
def stats():
    global frame_count, total_bandwidth
    fps = min(frame_count, 30)
    bandwidth = f"{total_bandwidth / 1024:.1f}KB/s"
    frame_count = 0
    total_bandwidth = 0
    return jsonify({'fps': fps, 'bandwidth': bandwidth})

if __name__ == '__main__':
    ip = get_wifi_ip()
    camera.set(cv2.CAP_PROP_FPS, 30)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    
    print("=" * 60)
    print("  SMART SPECTACLES PRO - PREMIUM EDITION")
    print("=" * 60)
    print()
    print("Camera: HD 720p @ 30fps")
    print()
    print("LAPTOP: http://localhost:5001")
    print("MOBILE: http://" + ip + ":5001")
    print()
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5001, debug=False, threaded=True)
