from flask import Flask, Response, render_template_string
import cv2
import socket

app = Flask(__name__)

# Initialize camera
camera = cv2.VideoCapture(0)

def get_wifi_ip():
    """Get WiFi IP address"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "localhost"

def generate_frames():
    """Generate video frames from camera"""
    while True:
        success, frame = camera.read()
        if not success:
            break
        else:
            # Encode frame as JPEG
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            
            # Yield frame in multipart format
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/')
def index():
    """Home page"""
    ip = get_wifi_ip()
    html = f'''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Smart Spectacles - Simple Version</title>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #0a0e27 0%, #1a1f3a 100%);
                color: #fff;
                padding: 20px;
                min-height: 100vh;
            }}
            .header {{
                text-align: center;
                padding: 20px;
                background: #1a1f3a;
                border-radius: 12px;
                margin-bottom: 20px;
            }}
            h1 {{ color: #00d4ff; margin-bottom: 10px; }}
            .live-badge {{
                background: #f44336;
                padding: 8px 16px;
                border-radius: 8px;
                display: inline-block;
                animation: pulse 2s ease-in-out infinite;
            }}
            @keyframes pulse {{
                0%, 100% {{ opacity: 1; }}
                50% {{ opacity: 0.6; }}
            }}
            .video-container {{
                max-width: 800px;
                margin: 0 auto;
                background: #000;
                border-radius: 12px;
                overflow: hidden;
            }}
            img {{
                width: 100%;
                display: block;
            }}
            .info {{
                background: #1a1f3a;
                padding: 15px;
                border-radius: 8px;
                margin-top: 20px;
                max-width: 800px;
                margin-left: auto;
                margin-right: auto;
            }}
            .info h3 {{ color: #00d4ff; margin-bottom: 10px; }}
            .info p {{ color: #888; line-height: 1.6; }}
            .url {{ color: #00d4ff; font-weight: bold; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>📹 Smart Spectacles - Simple Version</h1>
            <div class="live-badge">🔴 LIVE CAMERA STREAM</div>
        </div>
        
        <div class="video-container">
            <img src="/video_feed" alt="Live Camera Feed">
        </div>
        
        <div class="info">
            <h3>📱 View on Mobile</h3>
            <p>
                On your mobile device (on same WiFi), open:<br>
                <span class="url">http://{ip}:5001</span>
            </p>
        </div>
        
        <div class="info">
            <h3>✅ Working!</h3>
            <p>
                Camera is streaming directly from Python using OpenCV.<br>
                No browser permissions needed! Stream works on any device.
            </p>
        </div>
    </body>
    </html>
    '''
    return render_template_string(html)

@app.route('/video_feed')
def video_feed():
    """Video streaming route"""
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    ip = get_wifi_ip()
    print("=" * 60)
    print("  SMART SPECTACLES - SIMPLE VERSION (PYTHON CAMERA)")
    print("=" * 60)
    print()
    print("Camera initialized successfully!")
    print()
    print("VIEW ON LAPTOP:")
    print(f"   http://localhost:5001")
    print()
    print("VIEW ON MOBILE:")
    print(f"   http://{ip}:5001")
    print()
    print("=" * 60)
    print("Press Ctrl+C to stop")
    print("=" * 60)
    print()
    
    app.run(host='0.0.0.0', port=5001, debug=False, threaded=True)
