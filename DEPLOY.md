# 🚀 Deployment Guide - SentinelMind

## Quick Deploy to Render (Recommended - FREE)

### Step 1: Push to GitHub
Make sure your code is pushed to GitHub:
```bash
git add .
git commit -m "Add deployment files"
git push origin main
```

### Step 2: Deploy on Render

1. **Go to [Render.com](https://render.com)** and sign up/login (free account)

2. **Click "New +" → "Web Service"**

3. **Connect your GitHub repository:**
   - Select your `sentinelmind` repository
   - Click "Connect"

4. **Configure the service:**
   - **Name:** `sentinelmind` (or any name you like)
   - **Environment:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python main.py`
   - **Plan:** Free (or choose paid if needed)

5. **Environment Variables (optional):**
   - `HOST` = `0.0.0.0` (already set in render.yaml)
   - `PORT` will be auto-set by Render

6. **Click "Create Web Service"**

7. **Wait 2-3 minutes** for deployment to complete

8. **Your app will be live at:** `https://sentinelmind.onrender.com` (or your custom name)

---

## Alternative: Deploy to Railway (Also FREE)

1. Go to [railway.app](https://railway.app) and sign up
2. Click "New Project" → "Deploy from GitHub repo"
3. Select your `sentinelmind` repository
4. Railway will auto-detect Python and deploy
5. Your app will be live in ~2 minutes!

---

## Alternative: Deploy to Replit (Easiest for Sharing)

1. Go to [replit.com](https://replit.com) and sign up
2. Click "Create Repl" → "Import from GitHub"
3. Paste: `https://github.com/i-m-samarth-cs/sentinelmind`
4. Click "Import"
5. Click "Run" button
6. Share the Replit link instantly!

---

## Notes

- **Render** gives you a permanent URL (free tier spins down after inactivity)
- **Railway** is similar to Render
- **Replit** is best for quick demos and sharing

All three options are FREE and will give you a shareable link! 🎉
