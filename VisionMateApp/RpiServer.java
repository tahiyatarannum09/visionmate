
import java.io.*;
import java.net.*;
import java.util.*;
import org.opencv.core.*;
import org.opencv.imgcodecs.Imgcodecs;
import org.opencv.videoio.VideoCapture;
import org.opencv.videoio.Videoio;

public class RpiServer {

    // --- Configuration ---
    private static final int PORT = 5002;
    private static final String PAIRING_CODE = "123456";

    // --- Global Camera & State ---
    // Note: In a real app, you might want a more robust camera manager.
    private static VideoCapture camera = null;
    private static final Object cameraMutex = new Object();
    private static boolean cameraInitialized = false;

    // --- HTML Content (Premium Web UI) ---
    // Using Java Text Blocks (Java 15+)
    private static final String WEB_APP_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>VisionMate Premium</title>
    <style>
        :root {
            --bg-color: #0a0a1a;
            --glass-bg: rgba(255, 255, 255, 0.05);
            --glass-border: rgba(255, 255, 255, 0.1);
            --accent-blue: #00d4ff;
            --accent-green: #00ff88;
            --text-main: #ffffff;
            --text-dim: rgba(255, 255, 255, 0.6);
        }

        * { margin: 0; padding: 0; box-sizing: border-box; font-family: 'Segoe UI', Roboto, Helvetica, sans-serif; }
        
        body {
            background-color: var(--bg-color);
            background-image: 
                radial-gradient(circle at 10% 20%, rgba(0, 212, 255, 0.1) 0%, transparent 20%),
                radial-gradient(circle at 90% 80%, rgba(0, 255, 136, 0.1) 0%, transparent 20%);
            color: var(--text-main);
            height: 100vh;
            overflow: hidden;
            display: flex;
            flex-direction: column;
        }

        /* --- Screens --- */
        .screen {
            position: absolute;
            top: 0; left: 0; width: 100%; height: 100%;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            opacity: 0;
            pointer-events: none;
            transition: opacity 0.5s ease;
            backdrop-filter: blur(10px);
        }
        .screen.active {
            opacity: 1;
            pointer-events: all;
        }

        /* --- Pairing Screen --- */
        #pairing-screen {
            z-index: 10;
        }

        .logo {
            font-size: 3rem;
            font-weight: 800;
            background: linear-gradient(90deg, var(--accent-blue), var(--accent-green));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.5rem;
            letter-spacing: -2px;
            text-shadow: 0 0 30px rgba(0, 212, 255, 0.3);
        }
        
        .subtitle {
            color: var(--text-dim);
            margin-bottom: 3rem;
            font-size: 1.1rem;
            letter-spacing: 2px;
            text-transform: uppercase;
        }

        .glass-card {
            background: var(--glass-bg);
            border: 1px solid var(--glass-border);
            padding: 2.5rem;
            border-radius: 24px;
            width: 90%;
            max-width: 400px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.3);
            display: flex;
            flex-direction: column;
            gap: 1.5rem;
        }

        .input-group label {
            display: block;
            color: var(--text-dim);
            font-size: 0.9rem;
            margin-bottom: 0.5rem;
            margin-left: 0.5rem;
        }

        .input-field {
            width: 100%;
            background: rgba(0,0,0,0.3);
            border: 1px solid var(--glass-border);
            padding: 1.2rem;
            border-radius: 16px;
            color: white;
            font-size: 1.5rem;
            text-align: center;
            letter-spacing: 5px;
            transition: all 0.3s;
        }
        .input-field:focus {
            outline: none;
            border-color: var(--accent-blue);
            box-shadow: 0 0 20px rgba(0, 212, 255, 0.2);
        }

        .btn-primary {
            background: linear-gradient(135deg, var(--accent-blue), var(--accent-green));
            color: #000;
            border: none;
            padding: 1.2rem;
            border-radius: 16px;
            font-size: 1.2rem;
            font-weight: bold;
            cursor: pointer;
            transition: transform 0.2s, box-shadow 0.2s;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-top: 1rem;
        }
        .btn-primary:active {
            transform: scale(0.98);
        }

        /* --- Viewer Screen --- */
        #viewer-screen {
            background: black;
        }

        .video-container {
            width: 100%;
            height: 100%;
            position: relative;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        #video-stream {
            width: 100%;
            height: 100%;
            object-fit: cover;
        }

        .overlay-ui {
            position: absolute;
            top: 0; left: 0; width: 100%; height: 100%;
            background: linear-gradient(to bottom, rgba(0,0,0,0.8) 0%, transparent 20%, transparent 80%, rgba(0,0,0,0.8) 100%);
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            padding: 2rem;
            pointer-events: none;
        }

        .status-bar {
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .left-status { display: flex; gap: 1rem; align-items: center; }
        
        .live-badge {
            background: rgba(255, 0, 0, 0.2);
            color: #ff4444;
            border: 1px solid rgba(255, 68, 68, 0.5);
            padding: 0.5rem 1rem;
            border-radius: 20px;
            font-weight: bold;
            font-size: 0.9rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        .live-dot {
            width: 8px; height: 8px; background-color: currentColor; border-radius: 50%;
            animation: pulse 1s infinite alternate;
        }
        
        .latency-badge {
            background: rgba(255, 255, 255, 0.1);
            color: var(--accent-green);
            padding: 0.5rem 1rem;
            border-radius: 20px;
            font-weight: bold;
            font-size: 0.9rem;
            border: 1px solid rgba(0, 255, 136, 0.3);
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .bottom-controls {
            pointer-events: all;
            display: flex;
            justify-content: center;
            gap: 1rem;
        }

        .btn-icon {
            width: 60px; height: 60px;
            border-radius: 50%;
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.2);
            display: flex;
            align-items: center; justify-content: center;
            font-size: 1.5rem;
            color: white;
            cursor: pointer;
            transition: all 0.2s;
        }
        .btn-icon:hover { background: rgba(255,255,255,0.2); }
        .btn-disconnect {
            background: rgba(255, 68, 68, 0.2);
            border-color: rgba(255, 68, 68, 0.5);
            color: #ff4444;
        }

        @keyframes pulse { from { opacity: 0.5; } to { opacity: 1; } }
        
        .hidden { display: none; }
    </style>
</head>
<body>

    <!-- PAIRING SCREEN -->
    <div id="pairing-screen" class="screen active">
        <div class="logo">VisionMate</div>
        <div class="subtitle">Smart Vision Interface</div>
        
        <div class="glass-card">
            <div class="input-group">
                <label>ENTER ACCESS CODE</label>
                <input type="tel" id="code-input" class="input-field" placeholder="••••••" maxlength="6">
            </div>
            <button class="btn-primary" onclick="connect()">Connect</button>
        </div>
    </div>

    <!-- VIEWER SCREEN -->
    <div id="viewer-screen" class="screen">
        <div class="video-container">
            <img id="video-stream" src="" alt="Stream">

            <div class="overlay-ui">
                <div class="status-bar">
                    <div class="left-status">
                        <div class="live-badge">
                            <div class="live-dot"></div> LIVE
                        </div>
                        <div class="latency-badge">⚡ <span id="latency-val">--</span> ms</div>
                    </div>
                    <div style="font-weight: bold; opacity: 0.7;">1280x720 • 30FPS</div>
                </div>

                <div class="bottom-controls">
                    <button class="btn-icon btn-disconnect" onclick="disconnect()">✕</button>
                </div>
            </div>
        </div>
    </div>

    <script>
        const PREDEFINED_CODE = "123456";
        let latencyInterval;

        function connect() {
            const code = document.getElementById('code-input').value;
            if (code === PREDEFINED_CODE) {
                document.getElementById('pairing-screen').classList.remove('active');
                document.getElementById('viewer-screen').classList.add('active');
                const streamUrl = window.location.origin + "/video_feed?code=" + code;
                document.getElementById('video-stream').src = streamUrl;

                // Start Latency Loop
                startLatencyCheck();
            } else {
                alert("Invalid Code! Try 123456");
            }
        }

        function disconnect() {
            document.getElementById('video-stream').src = "";
            document.getElementById('viewer-screen').classList.remove('active');
            document.getElementById('pairing-screen').classList.add('active');
            document.getElementById('code-input').value = "";

            // Stop Latency Loop
            if (latencyInterval) clearInterval(latencyInterval);
        }

        function startLatencyCheck() {
            const latencyEl = document.getElementById('latency-val');
            
            latencyInterval = setInterval(() => {
                const start = Date.now();
                fetch('/ping?t=' + start)
                    .then(() => {
                        const end = Date.now();
                        const latency = end - start;
                        latencyEl.innerText = latency;

                        // Color coding
                        if (latency < 100) latencyEl.parentElement.style.color = '#00ff88';
                        else if (latency < 300) latencyEl.parentElement.style.color = '#ffaa00';
                        else latencyEl.parentElement.style.color = '#ff4444';
                    })
                    .catch(e => {
                        latencyEl.innerText = '999';
                        latencyEl.parentElement.style.color = '#ff4444';
                    });
            }, 1000);
        }
    </script>
</body>
</html>
""";

    public static void main(String[] args) {
        // Load OpenCV Native Library
        // Ensure you have opencv-xxx.jar in classpath and java.library.path set effectively
        try {
            System.loadLibrary(Core.NATIVE_LIBRARY_NAME);
        } catch (UnsatisfiedLinkError e) {
            System.err.println("Error: OpenCV Native Library not found. Please install OpenCV and set java.library.path.");
            // We'll continue, but camera will fail.
        }

        try (ServerSocket serverSocket = new ServerSocket(PORT)) {
            String ipAddress = getLocalIp();
            System.out.println("--- VisionMate Pi Server (Java) Started ---");
            System.out.println("Device IP: " + ipAddress);
            System.out.println("Web App URL: http://" + ipAddress + ":" + PORT + "/");

            while (true) {
                try {
                    Socket clientSocket = serverSocket.accept();
                    new Thread(new ClientHandler(clientSocket)).start();
                } catch (IOException e) {
                    System.err.println("Accept failed: " + e.getMessage());
                }
            }
        } catch (IOException e) {
            System.err.println("Failed to start server: " + e.getMessage());
        }
    }

    // --- Helper Functions ---

    private static String getLocalIp() {
        try (final DatagramSocket socket = new DatagramSocket()) {
            socket.connect(InetAddress.getByName("8.8.8.8"), 10002);
            return socket.getLocalAddress().getHostAddress();
        } catch (Exception e) {
            return "127.0.0.1";
        }
    }

    private static void initCamera() {
        synchronized (cameraMutex) {
            if (!cameraInitialized) {
                if (camera == null) {
                    camera = new VideoCapture();
                }
                camera.open(0);
                camera.set(Videoio.CAP_PROP_FRAME_WIDTH, 1280);
                camera.set(Videoio.CAP_PROP_FRAME_HEIGHT, 720);
                cameraInitialized = true;
            }
        }
    }

    // --- Client Handler ---

    static class ClientHandler implements Runnable {
        private final Socket clientSocket;

        public ClientHandler(Socket socket) {
            this.clientSocket = socket;
        }

        @Override
        public void run() {
            try (InputStream input = clientSocket.getInputStream();
                 OutputStream output = clientSocket.getOutputStream()) {

                // Read Request
                BufferedReader reader = new BufferedReader(new InputStreamReader(input));
                String firstLine = reader.readLine();
                if (firstLine == null) return;

                // Parse: "GET /path?query HTTP/1.1"
                StringToken st = new StringToken(firstLine);
                String method = st.nextToken();
                String url = st.nextToken();

                String path = url;
                String query = "";
                int qPos = url.indexOf('?');
                if (qPos != -1) {
                    path = url.substring(0, qPos);
                    query = url.substring(qPos + 1);
                }

                if (path.equals("/")) {
                    handleHome(output);
                } else if (path.equals("/discovery")) {
                    handleDiscovery(output);
                } else if (path.equals("/ping")) {
                    handlePing(output);
                } else if (path.equals("/video_feed")) {
                    handleVideoFeed(output, query);
                } else {
                    handleNotFound(output);
                }

            } catch (IOException e) {
                // Client likely disconnected
            } finally {
                try {
                    clientSocket.close();
                } catch (IOException e) {
                    // Ignore
                }
            }
        }

        private void sendResponse(OutputStream out, String header, String body) throws IOException {
             String response = header + body;
             out.write(response.getBytes());
             out.flush();
        }

        private void handleHome(OutputStream out) throws IOException {
            String header = "HTTP/1.1 200 OK\r\n" +
                            "Content-Type: text/html\r\n" +
                            "Content-Length: " + WEB_APP_HTML.getBytes().length + "\r\n" +
                            "\r\n";
            sendResponse(out, header, WEB_APP_HTML);
        }

        private void handleDiscovery(OutputStream out) throws IOException {
            String json = "{\"type\": \"visionmate_host\", \"name\": \"VisionMate Pi\", " +
                          "\"is_raspberry_pi\": true, \"status\": \"ready\"}";
            String header = "HTTP/1.1 200 OK\r\n" +
                            "Content-Type: application/json\r\n" +
                            "Content-Length: " + json.length() + "\r\n" +
                            "\r\n";
            sendResponse(out, header, json);
        }

        private void handlePing(OutputStream out) throws IOException {
            String body = "pong";
            String header = "HTTP/1.1 200 OK\r\n" +
                            "Content-Type: text/plain\r\n" +
                            "Content-Length: " + body.length() + "\r\n" +
                            "\r\n";
            sendResponse(out, header, body);
        }

        private void handleNotFound(OutputStream out) throws IOException {
            String body = "Not Found";
            String header = "HTTP/1.1 404 Not Found\r\n" +
                            "Content-Length: " + body.length() + "\r\n" +
                            "\r\n";
            sendResponse(out, header, body);
        }

        private void handleVideoFeed(OutputStream out, String query) throws IOException {
            if (!query.contains("code=" + PAIRING_CODE)) {
                String body = "Unauthorized";
                String header = "HTTP/1.1 401 Unauthorized\r\n" +
                                "Content-Type: text/plain\r\n" +
                                "Content-Length: " + body.length() + "\r\n" +
                                "\r\n";
                sendResponse(out, header, body);
                return;
            }

            // MJPEG Header
            String header = "HTTP/1.1 200 OK\r\n" +
                            "Content-Type: multipart/x-mixed-replace; boundary=frame\r\n" +
                            "\r\n";
            out.write(header.getBytes());
            out.flush();

            initCamera();

            Mat frame = new Mat();
            MatOfByte buffer = new MatOfByte();

            while (true) {
                boolean success = false;
                synchronized (cameraMutex) {
                    if (camera.read(frame)) {
                        success = true;
                    }
                }

                if (!success || frame.empty()) {
                    try { Thread.sleep(100); } catch (InterruptedException e) {}
                    continue;
                }

                // Encode to JPG
                Imgcodecs.imencode(".jpg", frame, buffer);
                byte[] imageBytes = buffer.toArray();

                String partHeader = "--frame\r\n" +
                                    "Content-Type: image/jpeg\r\n" +
                                    "Content-Length: " + imageBytes.length + "\r\n" +
                                    "\r\n";

                try {
                    out.write(partHeader.getBytes());
                    out.write(imageBytes);
                    out.write("\r\n".getBytes());
                    out.flush();
                } catch (IOException e) {
                    break; // Client disconnected
                }

                try { Thread.sleep(33); } catch (InterruptedException e) {}
            }
        }
        
        // Simple Tokenizer helper
        private static class StringToken {
            StringTokenizer st;
            public StringToken(String str) { st = new StringTokenizer(str); }
            public String nextToken() { return st.hasMoreTokens() ? st.nextToken() : ""; }
        }
    }
}
