# LumiFlix Telegram Streaming Backend

Backend server for streaming movies from Telegram to LumiFlix Flutter app.

## Features

- ✅ Stream any size file from Telegram
- ✅ Auto-refresh Telegram links (no expiration!)
- ✅ Seek/skip support (range requests)
- ✅ Chunked streaming for smooth playback
- ✅ CORS enabled for Flutter app
- ✅ Error handling and fallback

## Deployment to Railway

### Step 1: Install Railway CLI (Optional)

```bash
npm install -g @railway/cli
```

### Step 2: Deploy

**Option A: Using Railway CLI**

```bash
cd telegram_backend
railway login
railway init
railway up
```

**Option B: Using Railway Web (Easier!)**

1. Go to https://railway.app
2. Sign up/Login with GitHub
3. Click "New Project"
4. Select "Deploy from GitHub repo" or "Empty Project"
5. If empty project:
   - Click "Deploy"
   - Select "GitHub Repo"
   - Connect your repo
   - Select `telegram_backend` folder
6. Railway will auto-detect Python and deploy!

### Step 3: Get Your Backend URL

After deployment, Railway will give you a URL like:
```
https://your-app.railway.app
```

Copy this URL for Flutter app configuration.

## Environment Variables

Railway will automatically use:
- `PORT` - Auto-assigned by Railway
- Bot token is hardcoded in `app.py`

## Testing Locally

```bash
cd telegram_backend
pip install -r requirements.txt
python app.py
```

Server will run on http://localhost:5000

## API Endpoints

### Health Check
```
GET /
```

### Stream Movie
```
GET /stream/<file_id>
```

### File Info
```
GET /file-info/<file_id>
```

## Usage in Flutter App

```dart
final backendUrl = 'https://your-app.railway.app';
final streamUrl = '$backendUrl/stream/$telegramFileId';

VideoPlayerController.network(streamUrl);
```

## Troubleshooting

**Issue: Bot token invalid**
- Check BOT_TOKEN in app.py
- Verify bot is active

**Issue: File not found**
- Check file_id is correct
- Verify bot has access to channel

**Issue: Slow streaming**
- Normal for large files
- Depends on user's internet speed

## Support

For issues, contact: dhanathma143@gmail.com
