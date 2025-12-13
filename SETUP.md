# 🚀 CAFE Setup Guide

## Complete Installation and Configuration Steps

### Step 1: Clone and Navigate

```bash
cd d:\CODE\Fashion_Agent
```

### Step 2: Backend Setup

#### 2.1 Install Python Dependencies

```powershell
cd backend
pip install -e .
```

This installs:

- FastAPI & Uvicorn
- PyMongo (MongoDB driver)
- google-generativeai (Gemini AI)
- Pillow (image processing)
- NumPy (vector calculations)
- python-dotenv, pydantic, boto3, requests, beautifulsoup4, pytrends

#### 2.2 Configure Environment Variables

```powershell
Copy-Item .env.example .env
```

Edit `backend\.env` with your credentials:

```env
# MongoDB Atlas Connection
MONGODB_URI=mongodb+srv://USERNAME:PASSWORD@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
MONGODB_DB_NAME=fashion_cafe

# Google Gemini API Key (Get from https://ai.google.dev)
GOOGLE_API_KEY=AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
GEMINI_MODEL=gemini-2.0-flash-exp
GEMINI_VISION_MODEL=gemini-2.0-flash-exp
GEMINI_EMBEDDING_MODEL=models/text-embedding-004

# Vector Search Settings
VECTOR_DIMENSIONS=768

# Optional: AWS S3 for image storage
AWS_ACCESS_KEY_ID=your_aws_key
AWS_SECRET_ACCESS_KEY=your_aws_secret
AWS_S3_BUCKET=fashion-closet-images
AWS_REGION=us-east-1
```

#### 2.3 Get Google Gemini API Key

1. Go to https://ai.google.dev
2. Click "Get API Key"
3. Create new project or use existing
4. Copy API key to `.env` file

#### 2.4 Set Up MongoDB Atlas

**Create Free Cluster:**

1. Go to https://www.mongodb.com/cloud/atlas
2. Sign up for free account
3. Create new cluster (M0 Free Tier is fine for development)
4. Create database user:
   - Username: `cafe_user`
   - Password: Generate secure password
5. Whitelist IP address: `0.0.0.0/0` (for development)
6. Get connection string:
   - Click "Connect" → "Connect your application"
   - Copy connection string
   - Replace `<password>` with your database user password
   - Replace `<dbname>` with `fashion_cafe`

**Initialize Database:**

```powershell
python -c "from database import db_instance; db_instance.connect(); db_instance.initialize_collections()"
```

You should see:

```
INFO:__main__:Connected to MongoDB database: fashion_cafe
INFO:__main__:Database initialization complete
```

**Configure Vector Search Index:**

1. In MongoDB Atlas Console, go to your cluster
2. Click "Search" tab
3. Click "Create Search Index"
4. Select "JSON Editor"
5. Choose Database: `fashion_cafe`, Collection: `user_closet`
6. Paste this configuration:

```json
{
  "mappings": {
    "dynamic": false,
    "fields": {
      "embedding": {
        "type": "knnVector",
        "dimensions": 768,
        "similarity": "cosine"
      },
      "user_id": {
        "type": "string"
      }
    }
  }
}
```

7. Name it: `vector_index`
8. Click "Create Search Index"
9. Wait for index to build (2-5 minutes)

#### 2.5 Run Backend Server

```powershell
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

Expected output:

```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

**Test Backend:**
Open browser: http://localhost:8000/docs

You should see the FastAPI Swagger UI with all endpoints.

### Step 3: Frontend Setup

#### 3.1 Install Node Dependencies

```powershell
cd ..\frontend
npm install
```

This installs:

- React 19
- TypeScript
- Vite
- Tailwind CSS

#### 3.2 Configure Environment

```powershell
Copy-Item .env.example .env
```

The `.env` file should contain:

```env
VITE_API_URL=http://localhost:8000
```

#### 3.3 Configure Tailwind CSS

The project already has Tailwind installed. Verify `vite.config.ts` has:

```typescript
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
});
```

#### 3.4 Run Frontend Server

```powershell
npm run dev
```

Expected output:

```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5173/
  ➜  press h to show help
```

Open browser: http://localhost:5173

### Step 4: Test the System

#### 4.1 Upload Test Items

**Option A: Using UI**

1. Open http://localhost:5173
2. Click "Add Items" tab
3. Drag and drop or select clothing image
4. Wait for AI analysis (5-10 seconds)
5. Item appears in your closet

**Option B: Using API**

```powershell
# Prepare test image
$imagePath = "C:\path\to\clothing.jpg"

# Upload using curl (install from https://curl.se/windows/)
curl -X POST "http://localhost:8000/api/closet/items?user_id=demo_user" -F "file=@$imagePath"
```

#### 4.2 Run Trend Analysis

```powershell
curl -X POST http://localhost:8000/api/trends/update
```

Expected response:

```json
{
  "status": "success",
  "trend_id": "trend_week_50_2023_abc123",
  "variables_count": 5,
  "keywords_count": 10
}
```

#### 4.3 Update Trend Scores

```powershell
curl -X POST "http://localhost:8000/api/trends/score/update?user_id=demo_user"
```

Expected response:

```json
{
  "status": "success",
  "updated_count": 5,
  "high_score_items": [...]
}
```

#### 4.4 Get Outfit Recommendation

```powershell
curl -X POST "http://localhost:8000/api/recommendations/outfit?user_id=demo_user&occasion=Brunch"
```

Or use the UI:

1. Click "Get Outfit" tab
2. Select "Brunch" occasion
3. Click "Generate Outfit"
4. View your personalized outfit!

### Step 5: Verify Everything Works

#### Health Check

```powershell
curl http://localhost:8000/health
```

Should return:

```json
{
  "status": "healthy",
  "database": "connected"
}
```

#### Check Collections

In MongoDB Atlas:

1. Go to "Browse Collections"
2. You should see:
   - `user_closet` (your uploaded items)
   - `global_trends` (trend analysis results)
   - `users` (user profiles)

### Troubleshooting

#### Backend Issues

**"ModuleNotFoundError: No module named 'fastapi'"**

```powershell
pip install -e .
```

**"GOOGLE_API_KEY is not set"**

- Edit `backend\.env` and add your Gemini API key
- Restart the backend server

**"Failed to connect to MongoDB"**

- Check your `MONGODB_URI` in `.env`
- Verify username and password are correct
- Check network access in Atlas (whitelist IP)

**"No trend data available"**

- Run trend update: `curl -X POST http://localhost:8000/api/trends/update`

#### Frontend Issues

**"Cannot GET /"**

- Make sure backend is running on port 8000
- Check `VITE_API_URL` in `frontend\.env`

**"Network Error" when uploading**

- Verify backend is running: http://localhost:8000/health
- Check CORS settings in `backend\app.py`

**Tailwind styles not working**

- Run: `npm install tailwindcss @tailwindcss/vite`
- Restart dev server

#### MongoDB Issues

**"Vector search not working"**

- Verify vector index is created in Atlas Search
- Index must be named `vector_index`
- Wait for index to build (2-5 minutes)
- Check index has 768 dimensions

**"Duplicate key error"**

- Collection already has that week's trend
- Delete old trend or wait for next week

### Next Steps

#### Production Deployment

**Backend (Railway/Render):**

1. Push code to GitHub
2. Connect Railway/Render to repo
3. Set environment variables in dashboard
4. Deploy!

**Frontend (Vercel/Netlify):**

1. Connect repository
2. Set build command: `npm run build`
3. Set output directory: `dist`
4. Set `VITE_API_URL` to production backend URL
5. Deploy!

#### Schedule Trend Updates

**Windows Task Scheduler:**

```powershell
$action = New-ScheduledTaskAction -Execute "python" -Argument "-c `"import asyncio; from services.trend_watcher import trend_watcher; asyncio.run(trend_watcher.run_trend_watcher_job())`"" -WorkingDirectory "D:\CODE\Fashion_Agent\backend"

$trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At 3am

Register-ScheduledTask -TaskName "CAFE Trend Update" -Action $action -Trigger $trigger
```

**Linux Cron:**

```bash
# Edit crontab
crontab -e

# Add line (runs every Sunday at 3 AM)
0 3 * * 0 cd /path/to/backend && python -c "import asyncio; from services.trend_watcher import trend_watcher; asyncio.run(trend_watcher.run_trend_watcher_job())"
```

### Support

For issues or questions:

1. Check the main README.md
2. Review API documentation at http://localhost:8000/docs
3. Check MongoDB Atlas logs
4. Review backend logs in terminal

---

**🎉 Congratulations! Your Context-Aware Fashion Engine is now running!**
