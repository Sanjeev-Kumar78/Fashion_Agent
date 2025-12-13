# Troubleshooting Guide - Fashion Agent

## Common Errors and Solutions

### 1. KeyboardInterrupt Error (NORMAL - Not an Issue!)

```
asyncio.exceptions.CancelledError
KeyboardInterrupt
```

**Cause:** This happens when you stop the server with Ctrl+C  
**Solution:** This is **completely normal** and expected. Just ignore it.

**Why it happens:**

- FastAPI is cleaning up async tasks
- uvicorn is shutting down gracefully
- It's just showing the stack trace of the shutdown process

**Action Required:** ✅ None - this is normal behavior

---

### 2. Vector Search Index Warning (IMPORTANT!)

```
⚠ Without this index, semantic search features will not work properly.
```

**Cause:** MongoDB Atlas Vector Search index hasn't been created yet  
**Impact:** Semantic search features won't work (search closet, find similar items)  
**Solution:** Create the vector index in MongoDB Atlas

#### Quick Setup:

**Option 1: Run Setup Script**

```bash
cd backend
python setup_vector_index.py
```

This will show detailed instructions and export a config file.

**Option 2: Manual Setup in Atlas**

1. Go to https://cloud.mongodb.com
2. Navigate to your cluster → Search tab
3. Click "Create Search Index"
4. Select "JSON Editor"
5. Use this configuration:

```json
{
  "name": "vector_index",
  "type": "vectorSearch",
  "definition": {
    "fields": [
      {
        "type": "vector",
        "path": "embedding",
        "numDimensions": 768,
        "similarity": "cosine"
      }
    ]
  }
}
```

6. Database: `fashion_cafe` (or your DB name)
7. Collection: `user_closet`
8. Click "Create"
9. Wait ~5 minutes for index to build

**Verification:**

- Go back to Atlas Search tab
- You should see "vector_index" with status "Active"
- Test semantic search in the app

**Features affected if missing:**

- ❌ Semantic search in My Closet
- ❌ Find similar items
- ❌ Some outfit recommendation features

**Note:** You can still use the app without this index, but search will be limited to exact matches.

---

### 3. Module Not Found Errors

```
ModuleNotFoundError: No module named 'pyjwt'
ModuleNotFoundError: No module named 'bcrypt'
ModuleNotFoundError: No module named 'bs4'
```

**Solution:**

```bash
cd backend
pip install pyjwt bcrypt beautifulsoup4

# OR if using uv:
uv sync
```

---

### 4. Database Connection Errors

```
Failed to connect to MongoDB
```

**Causes & Solutions:**

**A. MongoDB URI incorrect**

- Check `.env` file has correct `MONGODB_URI`
- Format: `mongodb+srv://username:password@cluster.mongodb.net/`

**B. Network/Firewall issue**

- Check MongoDB Atlas Network Access settings
- Add your IP address to whitelist
- Or allow access from anywhere (0.0.0.0/0) for development

**C. MongoDB not running (local only)**

```bash
# If using local MongoDB
mongod --dbpath /path/to/data
```

---

### 5. Authentication Errors

#### "401 Unauthorized"

**Cause:** Token expired or invalid  
**Solution:**

1. Logout and login again
2. Check if token exists in browser DevTools → Application → IndexedDB
3. Token expires after 7 days

#### "User with this email already exists"

**Cause:** Email already registered  
**Solution:**

- Use different email, OR
- Login with existing credentials, OR
- Delete user from MongoDB and re-register

#### "Invalid email or password"

**Cause:** Wrong credentials  
**Solution:**

- Double check email and password
- Passwords are case-sensitive
- If forgotten, currently no reset option (coming soon)

---

### 6. CORS Errors

```
Access to fetch at 'http://localhost:8000' has been blocked by CORS policy
```

**Solution:**

**A. Check frontend is on correct port**

- Frontend should be on `localhost:5174` (or 5173)
- Backend CORS allows: 5173, 5174, 3000

**B. Update backend CORS if needed:**
In `backend/app.py`, line ~57:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173",
                   "http://localhost:5174",
                   "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Add your frontend URL if different.

---

### 7. Image Upload Failures

```
Failed to upload item
```

**Common Causes:**

**A. File size too large**

- Check backend logs for specific error
- Default max size is usually 10-16MB

**B. Invalid file format**

- Only images accepted: JPG, PNG, WEBP
- Check file extension

**C. GridFS not initialized**

- Check backend logs for "GridFS initialized"
- Restart backend if needed

**D. Not authenticated**

- Ensure you're logged in
- Check Authorization header in Network tab

---

### 8. Google Gemini API Errors

```
Error analyzing image with Gemini
```

**Causes & Solutions:**

**A. API Key missing/invalid**

- Check `.env` has `GOOGLE_API_KEY=your-key-here`
- Get key from: https://makersuite.google.com/app/apikey

**B. Quota exceeded**

- Free tier has limits
- Check usage at: https://makersuite.google.com/app/quota

**C. Rate limiting**

- Wait a few minutes
- Reduce upload frequency

---

### 9. Frontend Build Errors

```
Module not found: Can't resolve 'react-router-dom'
```

**Solution:**

```bash
cd frontend
npm install
# or
npm install react-router-dom localforage
```

---

### 10. Port Already in Use

```
Port 8000 is already in use
Port 5174 is already in use
```

**Solution:**

**Backend (port 8000):**

```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Mac/Linux
lsof -ti:8000 | xargs kill -9
```

**Frontend (port 5174):**

```bash
# Windows
netstat -ano | findstr :5174
taskkill /PID <PID> /F

# Mac/Linux
lsof -ti:5174 | xargs kill -9
```

**Or just use different port:**

```bash
# Backend
uvicorn app:app --port 8001

# Frontend
npm run dev -- --port 5175
```

---

## Debugging Tips

### Check Backend Status

```bash
curl http://localhost:8000/health
# Should return: {"status": "healthy", "database": "connected"}
```

### Check Auth

```bash
# Register
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","password":"test123","name":"Test User"}'

# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","password":"test123"}'
```

### Check Frontend Console

Press F12 → Console tab
Look for:

- Network errors (red)
- API call responses
- State updates

### Check Backend Logs

Backend terminal shows:

- API requests (INFO level)
- Errors (ERROR level)
- Database operations

### Check MongoDB

```bash
# Connect to MongoDB
mongosh "your-connection-string"

# Check collections
show collections

# Check users
db.users.find().pretty()

# Check closet items
db.user_closet.find().limit(5).pretty()
```

---

## Performance Issues

### Slow Image Analysis

- **Normal:** First analysis takes 3-5 seconds
- **Cause:** Gemini API processing time
- **Solution:** Be patient, this is expected

### Slow Search

- **If vector index exists:** Should be fast (<1s)
- **If no vector index:** Will be slower, uses fallback
- **Solution:** Create vector index (see section 2)

### Slow Frontend Loading

- **Clear browser cache:** Ctrl+Shift+Delete
- **Rebuild frontend:**
  ```bash
  cd frontend
  rm -rf node_modules package-lock.json
  npm install
  npm run dev
  ```

---

## Still Having Issues?

1. **Check all dependencies installed:**

   ```bash
   cd backend
   pip list | grep -E "(fastapi|pyjwt|bcrypt|pymongo)"

   cd frontend
   npm list react-router-dom localforage
   ```

2. **Restart everything:**

   - Stop backend (Ctrl+C)
   - Stop frontend (Ctrl+C)
   - Start backend: `python app.py`
   - Start frontend: `npm run dev`

3. **Check environment variables:**

   ```bash
   cd backend
   cat .env
   # Should have: MONGODB_URI, GOOGLE_API_KEY, JWT_SECRET_KEY
   ```

4. **Check file permissions:**

   - Backend can read/write files
   - .env file exists and readable

5. **Update dependencies:**

   ```bash
   cd backend
   pip install --upgrade -r requirements.txt

   cd frontend
   npm update
   ```

---

## Quick Health Check Checklist

Run this checklist to verify everything:

- [ ] MongoDB Atlas cluster is running
- [ ] `.env` file exists with correct values
- [ ] Backend starts without errors: `python app.py`
- [ ] Frontend starts without errors: `npm run dev`
- [ ] Can access http://localhost:8000/health
- [ ] Can access http://localhost:5174
- [ ] Can register new user
- [ ] Can login with user
- [ ] Can upload image
- [ ] Can view closet items
- [ ] Vector index created in Atlas (optional but recommended)

If all checked ✅, everything is working!

---

## Need More Help?

Check these files for detailed info:

- `AUTHENTICATION_COMPLETE.md` - Auth system details
- `INTEGRATION_COMPLETE.md` - Full integration guide
- `backend/README.md` - Backend documentation
- `BACKEND_ROUTES_SUMMARY.md` - API endpoints reference

**Remember:** The KeyboardInterrupt error is NORMAL and can be ignored! 🎉
