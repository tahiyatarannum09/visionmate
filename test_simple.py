"""
VisionMate - SIMPLE TEST VERSION
Minimal code to test connection
"""

import cv2
import base64
from flask import Flask, render_template, request
from flask_socketio import SocketIO

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# Simple fixed pairing code for testing
PAIRING_CODE = "123456"
camera = None

print(f"\n{'='*60}")
print(f"  TEST SERVER - Fixed Code: {PAIRING_CODE}")
print(f"  URL: http://192.168.0.3:5002/viewer?code=123456")
print(f"{'='*60}\n")

@app.route('/viewer')
def viewer():
    code = request.args.get('code', '')
    print(f"[DEBUG] Received: '{code}', Expected: '{PAIRING_CODE}'")
    
    if code != PAIRING_CODE:
        return f"<h1>Invalid Code</h1><p>You sent: {code}</p><p>Expected: {PAIRING_CODE}</p>"
    
    return render_template('visionmate_viewer.html',
                          session_token="test123",
                          server_public_key="test_key")

@app.route('/status')
def status():
    return {'pairing_code': PAIRING_CODE, 'status': 'running'}

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5002, debug=False, allow_unsafe_werkzeug=True)
