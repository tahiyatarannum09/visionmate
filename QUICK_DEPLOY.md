# 🚀 QUICK DEPLOY - 3 Steps Only!

## YOUR GOAL:
Help your blind friend in **another state** - works over internet!

---

## ⚡ FASTEST WAY (10 minutes):

### **STEP 1: Go to Render.com**
👉 **https://render.com/register**

- Sign up with GitHub (fastest)
- OR use email (free, no credit card)

---

### **STEP 2: Create New Web Service**

1. Click **"New +"** → **"Web Service"**
2. Choose **"Public Git repository"** OR **"Upload files"**

**If uploading files:**
- Upload: `cloud_server.py`
- Upload: `cloud_requirements.txt`

**Settings:**
```
Name: visionmate
Environment: Python 3
Build Command: pip install -r cloud_requirements.txt
Start Command: python cloud_server.py
Plan: Free
```

3. Click **"Create Web Service"**

---

### **STEP 3: Copy Your URL**

After 2-3 minutes, you'll get a URL like:
```
https://visionmate-abcd1234.onrender.com
```

**Copy this URL!**

---

## 📝 UPDATE YOUR CODE:

### In `visionmate_cloud.py` (line 13):
Change from:
```python
CLOUD_SERVER = "http://localhost:3000"
```

To:
```python
CLOUD_SERVER = "https://visionmate-abcd1234.onrender.com"  # Your URL
```

---

## ✅ DONE! NOW USE IT:

### **Your Friend (Blind Person):**
```bash
python visionmate_cloud.py
```
Hears: "Pairing code is 1-2-3-4-5-6"

### **You (Helper):**
1. Open VisionMate app
2. Enter code: `123456`
3. Tap Connect
4. **See video from anywhere!**

---

## 🎯 FILES YOU NEED:

Already created for you:
- ✅ `cloud_server.py` - Server code
- ✅ `cloud_requirements.txt` - Dependencies
- ✅ `visionmate_cloud.py` - Spectacles app
- ✅ `App_Cloud.tsx` - Mobile app

---

## 💡 QUICK TEST:

Before deploying, test with my server:

In `visionmate_cloud.py`:
```python
CLOUD_SERVER = "https://visionmate-demo.onrender.com"
```

Then run:
```bash
python visionmate_cloud.py
```

---

**Total time: 10 minutes**
**Cost: $0/month (FREE!)**
**Works: From ANYWHERE in the world!**

---

Ready? Go to: **https://render.com** 🚀
