# 🚀 QUICK FIX - Mobile Not Working

## ❌ THE PROBLEM

Your mobile is showing "Streaming" but with a **BLACK SCREEN** and **0 FPS**.

**Root Cause:** The laptop camera page is being accessed via IP address (http://10.218.158.197:5002), which prevents browser camera access due to security restrictions.

---

## ✅ THE SOLUTION (SIMPLE!)

### Step 1: On Your LAPTOP
**IMPORTANT:** Open this URL on your **laptop's Chrome browser**:
```
http://localhost:5002
```

**NOT** `http://10.218.158.197:5002` ❌

**Why?** Browsers only allow camera access via HTTPS or localhost for security.

---

### Step 2: On Your MOBILE
Keep using the IP address on mobile (this is correct):
```
http://10.218.158.197:5002/mobile
```

Or direct viewer link:
```
http://10.218.158.197:5002/viewer?code=XXXXXX
```
(Replace XXXXXX with the code shown on the laptop screen)

---

## 🎯 COMPLETE WORKFLOW

### Laptop (Camera Source):
1. Open: **http://localhost:5002**
2. Note the **6-digit pairing code** shown
3. **Allow camera permissions** when browser asks
4. Leave this tab open and visible

### Mobile (Viewer):
1. Connect to **same WiFi** as laptop
2. Open: **http://10.218.158.197:5002/mobile**
3. Enter the **pairing code** from laptop
4. Click "CONNECT SECURELY"
5. **You should now see the camera feed!** 🎉

---

## ⚠️ IMPORTANT NOTES

### ✅ DO:
- ✅ Use `localhost` on LAPTOP
- ✅ Use IP address on MOBILE
- ✅ Keep laptop tab VISIBLE (not minimized)
- ✅ Keep both devices on SAME WiFi

### ❌ DON'T:
- ❌ Use IP address on laptop (camera won't work)
- ❌ Use localhost on mobile (won't be able to connect)
- ❌ Minimize the laptop browser tab (camera auto-stops for privacy)
- ❌ Switch to different WiFi networks

---

## 🔧 If Still Not Working

1. **Check Laptop Camera:**
   - Make sure no other app is using the camera (Zoom, Teams, etc.)
   - Check if camera indicator light is ON
   - Try refreshing the laptop page

2. **Check Mobile Connection:**
   - Verify both devices show same WiFi name
   - Try pinging: `ping 10.218.158.197` from another device
   - Check firewall: Run `FIX_FIREWALL.bat` as admin

3. **Check Server:**
   - Make sure Python server is still running
   - Look for error messages in terminal window

---

## 📊 How to Verify It's Working

### On Laptop:
- Should see your face in camera preview
- "Camera" status should show "Active" (green)
- "Viewer Status" should show "Connected" (green)
- Frame count should be increasing

### On Mobile:
- Should see laptop's camera feed
- FPS should show ~20-30 FPS
- Latency should be low (< 100ms)
- "Streaming" indicator should be green

---

**Still having issues? Check the terminal window where the Python server is running for error messages.**
