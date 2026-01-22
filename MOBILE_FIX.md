# 🔧 TROUBLESHOOTING - Mobile Can't Connect

## ✅ SOLUTION FOUND!

Your **correct WiFi IP is: 192.168.0.3**

The previous IP (192.168.56.1) was a virtual network adapter, not your actual WiFi.

---

## 📱 **TRY THIS ON YOUR MOBILE NOW:**

Open Chrome on your Android phone and go to:

```
http://192.168.0.3:5000/viewer
```

---

## 🛡️ **Firewall Fix (If Still Not Working)**

**Option 1: Run the Fix Script**
- Double-click **`FIX_FIREWALL.bat`** (run as administrator if prompted)
- This adds a firewall rule to allow port 5000

**Option 2: Manual Firewall Fix**
1. Open Windows Firewall settings
2. Click "Allow an app through firewall"
3. Find Python and check both "Private" and "Public"
4. Click OK

---

## ✅ **Quick Checklist:**

- [ ] Mobile and laptop on SAME WiFi network?
- [ ] Using IP **192.168.0.3** (not 192.168.56.1)?
- [ ] Firewall rule added?
- [ ] Server still running? (Check the command window)
- [ ] Broadcast page open on laptop?

---

## 🎯 **Correct URLs:**

**Laptop (Broadcast):**
```
http://localhost:5000/broadcast
```

**Mobile (Viewer):**
```
http://192.168.0.3:5000/viewer
```

---

If it still doesn't work, the issue might be:
- Router settings blocking local network discovery
- Mobile network restrictions (try disabling mobile data)
- VPN active on mobile or laptop

Try these and it should work! 🚀
