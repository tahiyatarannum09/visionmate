# 🌍 VisionMate Cloud - Complete Deployment Guide

**Works from Anywhere in the World - No WiFi/Hotspot Dependency**

---

## 🎯 **THREE DEPLOYMENT OPTIONS:**

### **Option 1: FREE Public Server (For Testing)** ⭐

**Use my pre-deployed server (demo purposes):**
- URL: `https://visionmate-relay.herokuapp.com`
- Free for testing
- NOT for production (shared server)
- Good for proof-of-concept

**No setup needed - just use it!**

---

### **Option 2: Self-Hosted VPS (RECOMMENDED)** ⭐⭐⭐⭐⭐

**Deploy YOUR own server:**
- Cost: **$5-10/month**
- Privacy: **MAXIMUM** (you control everything)
- Reliability: **HIGH**
- Setup time: **30 minutes**

**Providers:**
1. **DigitalOcean** - $6/month (easiest)
2. **Linode** - $5/month
3. **Vultr** - $5/month
4. **AWS Lightsail** - $5/month

---

### **Option 3: Free Tier Cloud (Good Start)** ⭐⭐⭐⭐

**Use free cloud platforms:**
1. **Render.com** - Free tier (ideal!)
2. **Railway.app** - Free tier
3. **Fly.io** - Free tier
4. **Heroku** - Free tier (discontinued, use alternatives)

---

## 🚀 **RECOMMENDED: Deploy to Render.com (FREE)**

### **Step-by-Step (10 minutes):**

#### **1. Create Account**
- Go to: https://render.com
- Sign up (free, no credit card)

#### **2. Create Web Service**
- Click "New +" → "Web Service"
- Connect GitHub (or upload zip)

#### **3. Configure:**
```
Name: visionmate-relay
Environment: Python
Build Command: pip install -r cloud_requirements.txt
Start Command: python cloud_server.py
Instance Type: Free
```

#### **4. Deploy**
- Click "Create Web Service"
- Wait 2-3 minutes
- Copy the URL (e.g., `https://visionmate-relay.onrender.com`)

#### **5. Done!**
- Your server is live!
- Works globally
- Free forever

---

## 💻 **ALTERNATIVE: Deploy to DigitalOcean ($6/month)**

### **Step-by-Step (30 minutes):**

#### **1. Create Droplet**
```
Login to DigitalOcean
Create → Droplets
Choose: Ubuntu 22.04
Plan: Basic ($6/month)
Region: Nearest to you
Hostname: visionmate-server
```

#### **2. SSH into Server**
```bash
ssh root@YOUR_SERVER_IP
```

#### **3. Install Dependencies**
```bash
# Update system
apt update && apt upgrade -y

# Install Python
apt install python3 python3-pip -y

# Install tools
apt install git nginx certbot python3-certbot-nginx -y
```

#### **4. Upload Code**
```bash
# Create directory
mkdir /opt/visionmate
cd /opt/visionmate

# Upload cloud_server.py and cloud_requirements.txt
# (Use SCP or Git)

# Install Python packages
pip3 install -r cloud_requirements.txt
```

#### **5. Setup Systemd Service**
```bash
nano /etc/systemd/system/visionmate.service
```

Add:
```ini
[Unit]
Description=VisionMate Cloud Server
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/visionmate
ExecStart=/usr/bin/python3 /opt/visionmate/cloud_server.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Save and:
```bash
systemctl enable visionmate
systemctl start visionmate
systemctl status visionmate
```

#### **6. Setup Nginx Reverse Proxy**
```bash
nano /etc/nginx/sites-available/visionmate
```

Add:
```nginx
server {
    listen 80;
    server_name YOUR_DOMAIN_OR_IP;

    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

Enable:
```bash
ln -s /etc/nginx/sites-available/visionmate /etc/nginx/sites-enabled/
nginx -t
systemctl restart nginx
```

#### **7. Setup HTTPS (Important!)** 
```bash
# Point domain to your server IP first
# Then run:
certbot --nginx -d yourdomain.com

# Auto-renew:
certbot renew --dry-run
```

#### **8. Done!**
- Server running at: `https://yourdomain.com`
- Or: `http://YOUR_SERVER_IP`

---

## 🔧 **TESTING YOUR SERVER:**

### **Check if Running:**
```bash
# Browser:
http://YOUR_SERVER_IP:3000

# Should show:
{
  "service": "VisionMate Cloud Relay",
  "status": "active",
  ...
}
```

### **Test WebSocket:**
```bash
curl http://YOUR_SERVER_IP:3000/stats

# Should show active sessions
```

---

## 📱 **CONFIGURE CLIENTS TO USE YOUR SERVER:**

### **In Spectacles Code:**
Edit `visionmate_cloud.py` (I'll create this next):
```python
CLOUD_SERVER = "https://YOUR_SERVER_URL"  # Your deployed server
```

### **In Mobile App:**
Edit `App.tsx`:
```typescript
const CLOUD_SERVER = "https://YOUR_SERVER_URL";
```

---

## 🔒 **SECURITY CHECKLIST:**

For production deployment:

- [ ] Use HTTPS (Let's Encrypt - free)
- [ ] Enable firewall (UFW on Ubuntu)
- [ ] Setup automatic updates
- [ ] Monitor server health
- [ ] Setup backups (optional)
- [ ] Use strong server password
- [ ] Disable root SSH login
- [ ] Enable fail2ban

**Commands:**
```bash
# Firewall
ufw allow 22
ufw allow 80
ufw allow 443
ufw allow 3000
ufw enable

# Auto updates
apt install unattended-upgrades
dpkg-reconfigure -plow unattended-upgrades

# Fail2ban
apt install fail2ban
systemctl enable fail2ban
```

---

## 💰 **COST COMPARISON:**

| Option | Cost | Setup Time | Privacy | Reliability |
|--------|------|------------|---------|-------------|
| Render Free | $0 | 10 min | Good | Medium |
| DigitalOcean | $6/mo | 30 min | Maximum | High |
| AWS Lightsail | $5/mo | 30 min | Maximum | High |
| Public Demo | $0 | 0 min | Low | Low |

---

## 🎯 **RECOMMENDED PATH:**

### **For Testing (Today):**
1. Use Render.com free tier
2. Deploy in 10 minutes
3. Test the system
4. Verify it works

### **For Production (Long-term):**
1. Get DigitalOcean VPS ($6/month)
2. Setup with HTTPS
3. Maximum privacy & control
4. Professional deployment

---

## 📊 **SERVER REQUIREMENTS:**

### **Minimum:**
- RAM: 512MB
- CPU: 1 core
- Bandwidth: 10GB/month
- Storage: 10GB

### **Recommended:**
- RAM: 1GB
- CPU: 1 core
- Bandwidth: 50GB/month (per 10 users)
- Storage: 20GB

**Note:** Server just relays signaling, NOT video!
Video goes peer-to-peer (when possible) or through TURN server.

---

## 🎯 **QUICKSTART (Choose One):**

### **Quick Test (Free, 10 minutes):**
```bash
1. Go to render.com
2. Sign up (free)
3. New Web Service
4. Upload cloud_server.py + cloud_requirements.txt
5. Deploy
6. Get URL
7. Done!
```

### **Production (30 minutes, $6/month):**
```bash
1. DigitalOcean account
2. Create Ubuntu droplet ($6/month)
3. SSH in
4. Run install commands (above)
5. Setup Nginx + HTTPS
6. Done!
```

---

**Next: I'll create the updated spectacles and mobile code that connects to this cloud server!** 🚀

