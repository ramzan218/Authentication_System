# 🔧 Frontend Setup & Troubleshooting Guide

## ✅ Current Status

**Backend**: Running on http://localhost:8000  
**Frontend**: Running on http://localhost:5173  
**Login Page**: Working and displaying correctly

---

## 🎯 How to Use the Application

### Step 1: Create Frontend .env File

Create a file at `frontend/.env` with this content:

```env
VITE_API_BASE_URL=http://localhost:8000/api
```

**Note**: This file is git-ignored for security, so create it manually.

### Step 2: Register a New User

1. Open http://localhost:5173 in your browser
2. Click "Register" if not already on the registration form
3. Enter your email (e.g., `test@example.com`)
4. Create a strong password with:
   - At least 12 characters
   - Uppercase + lowercase letters
   - At least one digit
   - At least one special character
   - Example: `SecurePass123!@#`
5. Confirm your password
6. Click "Register"

### Step 3: Login

After registration, you'll be automatically logged in and redirected to the story generator.

If you need to login again:
1. Go to http://localhost:5173/login
2. Enter your email and password
3. Click "Login"

### Step 4: Create a Story

1. After login, you'll see the story generator
2. Enter a theme (e.g., "space adventure", "fantasy quest")
3. Click generate
4. Wait for the story to be created (this may take 30-60 seconds)
5. Once complete, you'll see your interactive story!

---

## 🔍 Testing the Backend API

You can test the backend directly at http://localhost:8000/docs

### Quick API Tests

**1. Register a User:**
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"SecurePass123!@#"}'
```

**2. Login:**
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"SecurePass123!@#"}'
```

This will return an `access_token` that you can use for authenticated requests.

**3. Create a Story (needs token):**
```bash
curl -X POST http://localhost:8000/api/stories/create \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE" \
  -d '{"theme":"space adventure"}'
```

---

## ⚠️ Troubleshooting

### Issue: "Email already registered"
**Solution**: Use a different email or login with the existing account.

### Issue: Password validation errors
**Solution**: Make sure your password meets all requirements:
- 12+ characters
- Has uppercase, lowercase, digit, and special character

### Issue: "Network error" or "Failed to fetch"
**Possible causes**:
1. Backend not running → Start with `python main.py` in backend folder
2. Wrong API URL → Check `.env` file has correct URL
3. CORS issues → Backend should allow `http://localhost:5173`

**Check**:
- Backend is running: http://localhost:8000/docs should load
- Frontend .env exists and has correct URL

### Issue: Cannot login after registration
**Solution**:
1. Check browser console for errors (F12 → Console tab)
2. Verify password is correct
3. Try logging in manually at http://localhost:5173/login

### Issue: Token not being saved
**Current Status**: The application uses `sessionStorage` which:
- ✅ Stores tokens securely
- ✅ Works across page refreshes
- ✅ Auto-expires when browser closes
- ⚠️ Requires login again after closing browser

This is by design for security. For persistent login, you would need to implement refresh token flow.

---

## 🔐 Security Features Active

Your application now has:

### Authentication
- ✅ JWT tokens with 60-minute expiry
- ✅ Bcrypt password hashing
- ✅ Strong password requirements
- ✅ Email validation

### Authorization
- ✅ Protected routes (must login to access)
- ✅ Users can only see their own data
- ✅ Token validation on every request

### Input Protection
- ✅ SQL injection prevention
- ✅ XSS prevention
- ✅ Input sanitization
- ✅ Length limits

### API Security
- ✅ Rate limiting (5 requests/minute for story creation)
- ✅ CORS protection
- ✅ Security headers
- ✅ WAF (Web Application Firewall)

---

## 📊 Application Flow

```
1. User visits http://localhost:5173
   ↓
2. Redirected to /login (if not authenticated)
   ↓
3. Register/Login → Receives JWT token
   ↓  
4. Token stored in sessionStorage
   ↓
5. Redirected to / (story generator)
   ↓
6. All API requests include Authorization header
   ↓
7. Backend validates token before processing
```

---

## 🎨 User Interface

### Login Page
- Beautiful gradient background
- Clean form design
- Real-time password validation
- Error messages display clearly
- Toggle between login/register

### Story Generator (after login)
- Theme input field
- Loading status indicator
- Error handling
- Automatic navigation to story when ready

---

## 📝 Important Notes

1. **Password Requirements**: The frontend validates passwords in real-time, showing which requirements are not met.

2. **Token Storage**: Tokens are stored in `sessionStorage` (not `localStorage`) for better security. This means:
   - Tokens persist across page refreshes
   - Tokens are cleared when you close the browser
   - Each browser tab gets its own session

3. **API Endpoints**: All backend routes are prefixed with `/api`:
   - Auth: `/api/auth/login`, `/api/auth/register`
   - Stories: `/api/stories/create`
   - Jobs: `/api/jobs/{job_id}`

4. **OpenAI API Key**: Make sure you have a valid OpenAI API key in `backend/.env` for story generation to work.

---

## 🚀 Next Steps

### For Production Deployment

1. **Update .env files**:
   - Backend: Set proper database URL, enable HTTPS
   - Frontend: Point to production API URL

2. **Build frontend**:
   ```bash
   cd frontend
   npm run build
   ```

3. **Deploy**:
   - Backend: Deploy to Heroku, AWS, or similar
   - Frontend: Deploy to Vercel, Netlify, or similar

4. **Security checklist**:
   - [ ] HTTPS enabled
   - [ ] Strong database password
   - [ ] Unique JWT_SECRET and FERNET_KEY
   - [ ] CORS restricted to your domain only
   - [ ] Environment variables in secure vault

---

## 📚 Documentation

- **Backend API Docs**: http://localhost:8000/docs
- **Security Documentation**: See `backend/SECURITY.md`
- **Setup Guide**: See `SECURITY_SETUP.md`

---

## 💡 Tips

1. **Open Browser DevTools** (F12) to see console logs and network requests
2. **Use the /docs endpoint** to test API directly before using frontend
3. **Check backend logs** if something doesn't work - they show detailed error messages
4. **SessionStorage can be inspected** in DevTools → Application → Session Storage

---

**Your application is fully functional and secure! 🎉**

If you encounter any issues not covered here, check:
1. Browser console (F12 → Console)
2. Backend logs in terminal
3. Network tab for failed requests
