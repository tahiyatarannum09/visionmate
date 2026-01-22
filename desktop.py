import webview
import threading
import sys
import time
from app import app, socketio

def run_server():
    # Run without debug/reloader for desktop mode to avoid thread issues
    # Use socketio.run for websocket support
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, use_reloader=False, allow_unsafe_werkzeug=True)

if __name__ == '__main__':
    # Start Flask in a background thread
    t = threading.Thread(target=run_server)
    t.daemon = True
    t.start()
    
    # Give the server a moment to start
    time.sleep(1)
    
    # Create the native window
    # Add mode=host so the server knows to generate a code immediately
    webview.create_window('OrbitShare', 'http://127.0.0.1:5000/?mode=host', width=1000, height=800)
    print("Starting WebView...")
    webview.start(debug=True)
    sys.exit()
