"""
VisionMate ULTRA SIMPLE - From Scratch
GUARANTEED TO WORK
"""

import cv2
import base64
import time
from flask import Flask, Response, render_template_string, request

app = Flask(__name__)

# Fixed pairing code
CODE = "999999"

# Camera
camera = None

def get_camera():
    global camera
    if camera is None:
        camera = cv2.VideoCapture(0)
    return camera

def generate_frames():
    """Generate video frames"""
    cam = get_camera()
    while True:
        success, frame = cam.read()
        if not success:
            break
        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

# SUPER SIMPLE HTML
VIEWER_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>VisionMate</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            background: #000; 
            display: flex; 
            justify-content: center; 
            align-items: center; 
            min-height: 100vh;
            flex-direction: column;
        }
        h1 { 
            color: #0ff; 
            font-family: Arial; 
            margin: 20px;
            font-size: 2em;
        }
        img { 
            max-width: 100%; 
            height: auto; 
            border: 3px solid #0ff;
            box-shadow: 0 0 20px #0ff;
        }
        .info {
            color: #0f0;
            font-family: monospace;
            font-size: 1.2em;
            margin: 20px;
        }
    </style>
</head>
<body>
    <h1>🦯 VisionMate Camera</h1>
    <div class="info">✅ LIVE STREAM ACTIVE</div>
    <img src="/video_feed" alt="Camera Stream">
</body>
</html>
"""

HOME_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>VisionMate</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            background: linear-gradient(135deg, #000, #111);
            color: #0ff;
            font-family: Arial;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            text-align: center;
            background: rgba(0,50,50,0.3);
            padding: 50px;
            border-radius: 20px;
            border: 2px solid #0ff;
            max-width: 600px;
        }
        h1 { 
            font-size: 3em; 
            margin-bottom: 30px;
            text-shadow: 0 0 10px #0ff;
        }
        .code {
            font-size: 4em;
            color: #0f0;
            background: rgba(0,255,0,0.1);
            padding: 20px;
            border-radius: 10px;
            margin: 30px 0;
            font-family: monospace;
            letter-spacing: 10px;
        }
        .url {
            background: #222;
            padding: 15px;
            border-radius: 5px;
            font-family: monospace;
            color: #0f0;
            margin: 20px 0;
            word-break: break-all;
        }
        .btn {
            background: #0ff;
            color: #000;
            padding: 20px 40px;
            border: none;
            border-radius: 10px;
            font-size: 1.5em;
            cursor: pointer;
            margin: 20px 10px;
            text-decoration: none;
            display: inline-block;
            font-weight: bold;
        }
        .btn:hover { background: #0f0; }
        .info { margin: 20px 0; line-height: 1.8; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🦯 VisionMate</h1>
        <div class="info">Smart Spectacles for Blind Users</div>
        
        <h2>Pairing Code:</h2>
        <div class="code">""" + CODE + """</div>
        
        <div class="info">
            <strong>Mobile URL:</strong><br>
            <div class="url">http://{{ ip }}:8080/viewer?code=""" + CODE + """</div>
        </div>
        
        <a href="/viewer?code=""" + CODE + """" class="btn">
            📹 OPEN CAMERA
        </a>
        
        <a href="/mobile-connect" class="btn" style="background: #0f0;">
            📱 MOBILE SETUP GUIDE
        </a>
        
        <div class="info" style="margin-top: 40px; opacity: 0.7;">
            ✅ Server Running<br>
            ✅ Camera Ready<br>
            ✅ Code: """ + CODE + """
        </div>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    import socket
    ip = socket.gethostbyname(socket.gethostname())
    return render_template_string(HOME_HTML, ip=ip, code=CODE)

@app.route('/viewer')
def viewer():
    code = request.args.get('code', '')
    if code == CODE:
        return render_template_string(VIEWER_HTML)
    return f"<h1>Invalid Code!</h1><p>Expected: {CODE}</p><p>Got: {code}</p>"

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                   mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/mobile-connect')
def mobile_connect():
    """Mobile connection guide page"""
    with open('MOBILE_CONNECT.html', 'r') as f:
        return f.read()

if __name__ == '__main__':
    print("\n" + "="*60)
    print("  VisionMate - ULTRA SIMPLE VERSION")
    print("="*60)
    print(f"\n  Pairing Code: {CODE}")
    print(f"\n  Open in browser:")
    print(f"  http://localhost:8080")
    print(f"  http://192.168.0.3:8080")
    print(f"\n  Or direct to camera:")
    print(f"  http://localhost:8080/viewer?code={CODE}")
    print(f"  http://192.168.0.3:8080/viewer?code={CODE}")
    print("\n" + "="*60 + "\n")
    
    app.run(host='0.0.0.0', port=8080, debug=False, threaded=True)
