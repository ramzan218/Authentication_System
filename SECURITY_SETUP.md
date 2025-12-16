# Security Setup Guide

## Quick Start Security Setup

### 1. Generate Security Keys

Before running the application, you MUST generate secure keys:

```bash
cd backend
python scripts/generate_secrets.py
```

This will output secure keys. Copy them to your `.env` file.

### 2. Update Environment Variables

Edit `backend/.env` and update these critical values:

```env
# REQUIRED - Replace with generated values
JWT_SECRET=<paste-generated-jwt-secret>
FERNET_KEY=<paste-generated-fernet-key>

# REQUIRED - Your OpenAI API key
OPENAI_API_KEY=<your-openai-api-key>

# Database (update for production)
DATABASE_URL=sqlite:///./databse.db
```

### 3. Production Configuration

For production deployment, update these additional settings:

```env
# Enable HTTPS
FORCE_HTTPS=true
COOKIE_SECURE=true

# Set your domain
CORS_ORIGINS=https://yourdomain.com

# Use PostgreSQL with TLS
DATABASE_URL=postgresql://user:pass@host:5432/db?sslmode=require

# Reduce logging verbosity
LOG_LEVEL=WARNING
DEBUG=false
```

### 4. Frontend Configuration

Create `frontend/.env`:

```env
VITE_API_BASE_URL=http://localhost:8000/api
```

For production, update to your actual API URL.

## Security Checklist

### Before First Run

- [ ] Generated JWT_SECRET and FERNET_KEY
- [ ] Updated .env with all required values
- [ ] Never committed .env to version control
- [ ] Verified .env is in .gitignore

### Before Production Deployment

- [ ] All secrets are unique (different from development)
- [ ] HTTPS is enabled (FORCE_HTTPS=true)
- [ ] Secure cookies enabled (COOKIE_SECURE=true)
- [ ] CORS origins are restrictive (only your domains)
- [ ] Database uses strong password and TLS
- [ ] LOG_LEVEL set to WARNING or ERROR
- [ ] DEBUG set to false
- [ ] Reviewed SECURITY.md documentation
- [ ] Set up database backups
- [ ] Configured log rotation
- [ ] Set up monitoring/alerting

## Testing Security

### Test Authentication

```bash
# Register a user
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "SecureP@ssw0rd123!"
  }'

# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "SecureP@ssw0rd123!"
  }'
```

### Test Rate Limiting

```bash
# This should be blocked after 5 requests
for i in {1..10}; do
  curl http://localhost:8000/api/stories/create
done
```

### Test WAF

```bash
# SQL Injection attempt (should be blocked)
curl "http://localhost:8000/api/stories?id=1' OR '1'='1"

# Path traversal attempt (should be blocked)
curl "http://localhost:8000/api/../../../etc/passwd"
```

## Common Issues

### "JWT_SECRET env var required"
- Run `python scripts/generate_secrets.py`
- Copy JWT_SECRET to .env file
- Restart the application

### "FERNET_KEY env var required"
- Run `python scripts/generate_secrets.py`
- Copy FERNET_KEY to .env file
- Restart the application

### CORS errors in browser
- Check CORS_ORIGINS in backend/.env
- Ensure your frontend URL is included
- For development: `CORS_ORIGINS=http://localhost:3000,http://localhost:5173`

### "Access forbidden" errors
- Check you're logged in
- Verify JWT token is being sent in Authorization header
- Check token hasn't expired (default: 60 minutes)

## Security Features

This application includes:

✅ **Authentication**: JWT-based with access and refresh tokens  
✅ **Password Security**: Bcrypt hashing, strong password requirements  
✅ **MFA Support**: TOTP-based two-factor authentication  
✅ **Input Validation**: Pydantic schemas, length limits, sanitization  
✅ **SQL Injection Prevention**: SQLAlchemy ORM, query parameterization  
✅ **XSS Prevention**: Input sanitization, CSP headers  
✅ **CSRF Protection**: SameSite cookies  
✅ **Rate Limiting**: Per-user and IP-based limits  
✅ **Security Headers**: HSTS, X-Frame-Options, etc.  
✅ **WAF**: Basic web application firewall  
✅ **Encryption**: Fernet for sensitive data  
✅ **Authorization**: Resource ownership checks  
✅ **Secure Sessions**: HttpOnly cookies, secure flags  
✅ **Logging**: Security event tracking  

## Additional Resources

- [SECURITY.md](backend/SECURITY.md) - Comprehensive security documentation
- [OWASP Top 10](https://owasp.org/www-project-top-ten/) - Web security best practices
- [JWT Best Practices](https://tools.ietf.org/html/rfc8725) - JWT security guidelines

## Support

For security questions or issues:
1. Review this guide and SECURITY.md
2. Check application logs
3. Verify environment configuration
4. Test with provided curl commands

**Never share your JWT_SECRET, FERNET_KEY, or database credentials!**
