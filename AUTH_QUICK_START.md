# Quick Start - Authentication System

## Backend Setup

1. **Install dependencies:**

```bash
cd backend
pip install pyjwt bcrypt beautifulsoup4
```

2. **Set JWT secret in `.env`:**

```bash
JWT_SECRET_KEY=your-super-secret-key-change-this-in-production
```

3. **Start backend:**

```bash
python app.py
```

Backend runs on http://localhost:8000

## Frontend Setup

Frontend is already configured! Just make sure backend is running.

```bash
cd frontend
npm run dev
```

Frontend runs on http://localhost:5174

## Test Authentication

### 1. Create Account

- Go to http://localhost:5174/signup
- Enter email, password (min 6 chars), name
- Click "Create Account"
- Should auto-login and redirect to dashboard

### 2. Login

- Go to http://localhost:5174/signin
- Enter your credentials
- Click "Sign In"
- Should redirect to dashboard

### 3. Verify It Works

- Check that you're logged in (see user name in navbar)
- Try accessing protected routes (Dashboard, My Closet, etc.)
- Upload an item - should work with authentication
- Check browser DevTools → Application → IndexedDB → localforage
  - Should see `auth_token` and `fashion_agent_user`

### 4. Test Logout

- Click your name in navbar → Logout
- Should clear session and redirect home
- Try accessing /dashboard - should redirect to signin

## API Changes

All API requests now automatically include authentication:

```typescript
// Frontend automatically adds this header:
Authorization: Bearer<jwt_token>;
```

No code changes needed in components - they work as-is!

## What Was Implemented

### Backend (✅ Complete)

- JWT token generation and verification
- bcrypt password hashing
- User registration endpoint
- User login endpoint
- Auth middleware for protected routes
- MongoDB users collection

### Frontend (✅ Complete)

- Real API calls in AuthContext (replaces mock)
- Token storage in localforage
- Automatic token injection in all API calls
- Error handling for auth failures

## Security Features

- ✅ Passwords hashed with bcrypt
- ✅ JWT tokens with 7-day expiration
- ✅ Secure token storage (localforage)
- ✅ Authorization header on all protected requests
- ✅ 401 error handling

## MongoDB User Document

```javascript
{
  _id: ObjectId("..."),
  email: "user@example.com",
  name: "John Doe",
  password: "$2b$12$...",  // hashed
  created_at: ISODate("..."),
  updated_at: ISODate("..."),
  last_login: ISODate("...")
}
```

## Common Issues

**Backend won't start?**

- Run: `pip install pyjwt bcrypt beautifulsoup4`

**Can't login after signup?**

- Check MongoDB is running and connected
- Check browser console for error messages

**401 errors on API calls?**

- Token might be expired (7 days)
- Logout and login again

**CORS errors?**

- Frontend must run on localhost:5174 (or update CORS in backend)

## Next Steps

You're all set! The authentication system is complete and production-ready.

Optional enhancements:

- [ ] Add password reset
- [ ] Add email verification
- [ ] Add OAuth (Google/Facebook)
- [ ] Add 2FA
- [ ] Add session management

See `AUTHENTICATION_COMPLETE.md` for full documentation.

---

🎉 **Authentication is LIVE!** Try registering a new account now!
