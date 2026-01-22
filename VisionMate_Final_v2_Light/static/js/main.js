document.addEventListener('DOMContentLoaded', () => {
    // Elements
    const transferStatus = document.getElementById('transfer-status');
    const fileInput = document.getElementById('file-input');
    const sendBtn = document.getElementById('send-btn');

    // Stream Elements
    const streamSection = document.getElementById('stream-section');
    const startCamBtn = document.getElementById('start-cam-btn');
    const localVideo = document.getElementById('local-video');
    const streamCanvas = document.getElementById('stream-canvas');
    const remoteFeed = document.getElementById('remote-feed');
    const broadcasterControls = document.getElementById('broadcaster-controls');
    const viewerControls = document.getElementById('viewer-controls');

    // State
    let sessionId = null;
    let socket = null;
    let isConnected = false;
    let role = 'unknown'; // 'broadcaster' or 'viewer'
    let streamingInterval = null;

    // Initialize
    init();

    function init() {
        console.log("App Initialized");

        // Initialize SocketIO
        socket = io();

        // Socket Events
        setupSocketEvents();

        createSession(); // Generate or check for session code

        // UI Event Listeners
        const connectBtn = document.getElementById('connect-partner-btn');
        if (connectBtn) {
            connectBtn.addEventListener('click', connectToPartner);
        }

        if (startCamBtn) {
            startCamBtn.addEventListener('click', startCamera);
        }

        const captureBtn = document.getElementById('capture-btn');
        if (captureBtn) {
            captureBtn.addEventListener('click', () => {
                // Laptop B sends command to Mobile
                socket.emit('sync_command', { room: sessionId, command: 'capture' });
            });
        }
    }

    function setupSocketEvents() {
        socket.on('connect', () => {
            console.log("Socket Connected:", socket.id);
        });

        socket.on('status_update', (data) => {
            console.log("Status Update:", data.msg);
            // If someone joined, update UI
            isConnected = true;
            updateConnectionUI();
        });

        socket.on('update_feed', (imageData) => {
            // Viewer Logic: Update Image Source
            if (role === 'viewer') {
                remoteFeed.src = imageData;
            }
        });

        socket.on('execute_command', (command) => {
            console.log("Received data command:", command);
            if (command === 'capture') {
                alert("Remote Capture Triggered!");
                // Here we could save the current frame or flash screen
            }
        });
    }

    function createSession() {
        if (typeof SERVER_PRE_CODE !== 'undefined' && SERVER_PRE_CODE) {
            // Use Server Side Generated Code (Robust Mode)
            sessionId = SERVER_PRE_CODE;

            // Display Code
            const codeDisplay = document.getElementById('generated-code-display');
            if (codeDisplay) codeDisplay.innerText = sessionId.split('').join(' ');

            // Display Host URL
            const hostDisplay = document.getElementById('host-url-display');
            if (hostDisplay && SERVER_HOST_IP) {
                hostDisplay.innerText = `http://${SERVER_HOST_IP}:${SERVER_PORT}`;
            }

            role = 'hub';
            joinRoom(sessionId, role);
            return;
        }

        // Fallback to fetch for some reason
        // Use absolute URL to be safe in WebView
        fetch('http://127.0.0.1:5000/generate-code')
            .then(res => res.json())
            .then(data => {
                sessionId = data.code;

                // Display Code
                const codeDisplay = document.getElementById('generated-code-display');
                if (codeDisplay) codeDisplay.innerText = sessionId.split('').join(' ');

                // Display Host URL
                const hostDisplay = document.getElementById('host-url-display');
                if (hostDisplay) {
                    // Check if local IP is valid/useful
                    const hostIP = (data.host_ip && data.host_ip !== '127.0.0.1') ? data.host_ip : window.location.hostname;
                    hostDisplay.innerText = `http://${hostIP}:${data.port}`;
                }

                // Host auto-joins as viewer (initially) or just waits?
                // For this MVP, let's say Host is "Laptop A" (Hub)
                role = 'hub';
                joinRoom(sessionId, role);
            })
            .catch(err => {
                console.error("Failed to create session", err);
                const hostDisplay = document.getElementById('host-url-display');
                if (hostDisplay) hostDisplay.innerText = "Error: " + err.message;
                const codeDisplay = document.getElementById('generated-code-display');
                if (codeDisplay) codeDisplay.innerText = "ERROR";
            });
    }

    function connectToPartner() {
        const input = document.getElementById('partner-code-input');
        const code = input.value.trim();
        if (!code || code.length < 6) {
            alert("Please enter a valid 6-digit code");
            return;
        }

        sessionId = code;

        // Determine Role based on device type (simplistic check)
        // If mobile -> Broadcaster. If Desktop -> Viewer
        const isMobile = /iPhone|iPad|iPod|Android/i.test(navigator.userAgent);
        role = isMobile ? 'broadcaster' : 'viewer';

        joinRoom(sessionId, role);
    }

    function joinRoom(id, userRole) {
        socket.emit('join', { room: id, role: userRole });

        isConnected = true;
        updateConnectionUI();

        // Show Stream Section
        document.getElementById('pairing-section').classList.add('hidden');
        streamSection.classList.remove('hidden');

        if (userRole === 'broadcaster') {
            broadcasterControls.classList.remove('hidden');
        } else if (userRole === 'viewer') {
            viewerControls.classList.remove('hidden');
        }
    }

    function updateConnectionUI() {
        const badge = document.getElementById('connection-status');
        badge.innerText = "Connected";
        badge.classList.add('connected');
    }

    // --- Streaming Logic ---

    function startCamera() {
        navigator.mediaDevices.getUserMedia({ video: { width: 320, height: 240 }, audio: false })
            .then(stream => {
                localVideo.srcObject = stream;
                localVideo.classList.remove('hidden');

                // Start sending frames
                const ctx = streamCanvas.getContext('2d');
                streamCanvas.width = 320;
                streamCanvas.height = 240;

                streamingInterval = setInterval(() => {
                    if (!isConnected) return;

                    // Draw video frame to canvas
                    ctx.drawImage(localVideo, 0, 0, 320, 240);

                    // Convert to JPEG Base64
                    const dataURL = streamCanvas.toDataURL('image/jpeg', 0.5); // Quality 0.5

                    // Emit to Server
                    socket.emit('camera_frame', { room: sessionId, image: dataURL });

                }, 100); // 10 FPS (1000ms / 100ms)

                startCamBtn.innerText = "Camera Active";
                startCamBtn.disabled = true;
            })
            .catch(err => {
                console.error("Camera Error", err);
                alert("Could not access camera. Ensure permissions are granted and context is secure (localhost or HTTPS).");
            });
    }

});
