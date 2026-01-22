from flask import Flask, Response, render_template_string
import cv2
import time

app = Flask(__name__)
camera = None

def get_camera():
    global camera
    if camera is None or not camera.isOpened():
        print("[DEBUG] Opening Camera 0 (DSHOW)...")
        camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not camera.isOpened():
             print("[DEBUG] Failed. Trying default...")
             camera = cv2.VideoCapture(0)
    return camera

def generate_frames():
    cam = get_camera()
    while True:
        success, frame = cam.read()
        if not success:
            print("[DEBUG] Failed to read frame")
            time.sleep(1)
            continue
        else:
            ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 50])
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
        time.sleep(0.05)

@app.route('/')
def index():
    return """
    <html>
    <body style="background:black; color:white; text-align:center;">
        <h1>VisionMate Diagnostic</h1>
        <p>If you see the video below, the network and camera are OK.</p>
        <img src="/video_feed" style="width:100%; max-width:640px; border:2px solid red;">
    </body>
    </html>
    """

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    print("STARTING DIAGNOSTIC SERVER ON 0.0.0.0:5002")
    app.run(host='0.0.0.0', port=5002, debug=False, threaded=True)
