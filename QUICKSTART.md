# 🚀 OrbitShare - Quick Start Guide

## ⚡ Fastest Way to Start

### Windows
Simply double-click: **`START.bat`**

### Manual Start
```bash
python app.py
```

---

## 🌐 Access URLs

After starting the server, you'll see your IP address. Use these URLs:

### Main Landing Page
- **Local**: https://localhost:5050
- **Network**: https://YOUR_IP:5050

### Direct Features
| Feature | URL |
|---------|-----|
| 📸 Start Broadcasting | Landing page → "Start Broadcasting" button |
| 📱 Mobile Camera | Scan QR code shown after creating session |
| 👁️ Viewer | Use viewer link from session creation |
| 📁 File Transfer | https://YOUR_IP:5050/files |

---

## 🎯 How It Works

### 1️⃣ Start Broadcasting
1. Open the landing page on your laptop
2. Click **"Start Broadcasting"**
3. A QR code will appear with session links

### 2️⃣ Connect Mobile Camera
1. Scan the QR code with your mobile device
2. Grant camera permissions when prompted
3. Your mobile camera feed will start streaming

### 3️⃣ View on Other Devices
1. Share the viewer link (shown in the QR code section)
2. Anyone with the link can view the stream
3. Multiple viewers can watch simultaneously

### 4️⃣ File Transfer
1. Navigate to https://YOUR_IP:5050/files
2. Upload or download files
3. All devices on the same network can share files

---

## 🔧 Troubleshooting

### "Camera not working on mobile"
- Make sure you're using **HTTPS** (not HTTP)
- Grant camera permissions when your browser asks
- If using Android Chrome, you may need to accept the self-signed certificate

### "Can't connect from mobile"
- Make sure both devices are on the **same WiFi network**
- Check if Windows Firewall is blocking port 5050
- Run `FIX_FIREWALL.bat` to automatically configure firewall

### "SSL Certificate Warning"
- This is normal with self-signed certificates
- Click "Advanced" → "Proceed to localhost (unsafe)"
- This is safe for local network use

### "Port already in use"
- Close any running instances of the app
- Check Task Manager and kill any `python.exe` processes
- Try restarting your computer

---

## 📋 Requirements

The application will auto-install these packages:
- Flask (Web framework)
- Flask-SocketIO (Real-time communication)
- pyOpenSSL (HTTPS support)

---

## 🔐 Security Notes

- The app uses HTTPS with a self-signed certificate for camera access
- Only works on your local network (not internet accessible)
- Clear the `uploads` folder periodically to free up space
- Session IDs are randomly generated 6-digit codes

---

## 💡 Pro Tips

1. **Bookmark the landing page** for quick access
2. **Pin the browser tab** with the viewer for easy monitoring
3. **Use File Transfer** to quickly share files between devices
4. **Multiple sessions** can run simultaneously with different session IDs
5. **Check the console** for real-time connection logs

---

## 🆘 Need Help?

If you encounter any issues:
1. Check the console output for error messages
2. Ensure Python 3.7+ is installed
3. Verify all devices are on the same network
4. Try running as administrator if firewall issues persist

---

**Happy Streaming! 📹✨**
