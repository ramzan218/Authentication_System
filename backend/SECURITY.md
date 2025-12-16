# Security Documentation

## Overview
This document outlines the security measures implemented in the Choose Your Own Adventure AI application.

## Security Features Implemented

### 1. Authentication & Authorization

#### JWT-based Authentication
- **Access Tokens**: Short-lived tokens (60 minutes default) for API access
- **Refresh Tokens**: Long-lived tokens (7 days default) stored as HttpOnly cookies
- **Token Revocation**: Blacklist mechanism for logout functionality
- **Token Validation**: Validates signature, expiration, and revocation status

#### Multi-Factor Authentication (MFA)
- TOTP-based 2FA support using `pyotp`
- Encrypted MFA secrets using Fernet encryption
- QR code provisioning URI generation

#### Password Security
- **Bcrypt Hashing**: Adaptive hashing with automatic salt generation
- **Password Requirements**:
  - Minimum 12 characters
  - At least one uppercase letter
  - At least one lowercase letter
  - At least one digit
  - At least one special character
  - Protection against common passwords

### 2. Input Validation & Sanitization

#### Pydantic Schema Validation
- Type checking for all API inputs
- Field-level validators for complex validation rules
- Automatic data normalization (e.g., email lowercasing)

#### Input Sanitization
- HTML/XSS prevention using `bleach` library
- Length limits on all user inputs
- Whitespace trimming and normalization

#### WAF (Web Application Firewall)
- SQL injection detection in query parameters
- XSS pattern detection
- Path traversal prevention
- Malicious user agent blocking
- Request size limits (default 1MB)

### 3. Data Protection

#### Encryption
- **Fernet Symmetric Encryption**: For sensitive database fields (MFA secrets)
- **TLS/HTTPS**: Enforced in production via middleware
- **Database Connections**: SSL/TLS for PostgreSQL connections

#### Secrets Management
- All secrets stored in environment variables
- No hardcoded credentials
- Separate development and production configurations
- Required secrets validation at startup (fail-fast)

### 4. API Security

#### CORS (Cross-Origin Resource Sharing)
- Explicit origin whitelist (no wildcards)
- Credentials support enabled only for trusted origins
- Specific methods and headers allowed

#### Rate Limiting
- Per-user rate limiting (when authenticated)
- IP-based rate limiting (for anonymous requests)
- Configurable limits per endpoint
- Implemented using `slowapi`

#### Security Headers
- `Strict-Transport-Security`: HSTS enforcement
- `X-Frame-Options`: Clickjacking prevention
- `X-Content-Type-Options`: MIME sniffing prevention
- `Referrer-Policy`: Information leakage prevention
- `Content-Security-Policy`: XSS mitigation

### 5. Session Security

#### Cookie Security
- HttpOnly cookies for refresh tokens
- Secure flag in production
- SameSite policy (Lax)
- Path-restricted cookies
- Configurable expiration

#### Session Management
- Unique session IDs (UUIDs)
- No session fixation vulnerabilities
- Proper session cleanup on logout

### 6. Error Handling

#### Secure Error Messages
- Generic error messages to clients
- Detailed logging server-side only
- No stack traces exposed to users
- Consistent error response format

#### Logging
- Security event logging (failed logins, access attempts, etc.)
- Structured logging with timestamps
- Separate log levels (DEBUG, INFO, WARNING, ERROR)
- Log file rotation support

### 7. Authorization

#### Resource-Level Authorization
- Users can only access their own jobs
- Ownership verification for all resources
- Role-based access control ready (is_superuser field)

#### Endpoint Protection
- All story creation/access requires authentication
- Job status checks verify ownership
- Protected admin endpoints (if implemented)

### 8. Additional Security Measures

#### Request Validation
- Content-Type validation
- Request size limits
- Query parameter validation
- Header validation

#### Attack Prevention
- CSRF protection via SameSite cookies
- SQL injection prevention (SQLAlchemy ORM)
- XSS prevention (input sanitization + CSP headers)
- Path traversal prevention
- Command injection prevention

#### Monitoring & Auditing
- Security event logging
- Failed authentication tracking
- Rate limit violation logging
- Optional Prometheus metrics support

## Environment Variables

### Required Security Variables
```bash
# JWT Configuration
JWT_SECRET=<generate-with-secrets.token_urlsafe(32)>
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7

# Encryption
FERNET_KEY=<generate-with-Fernet.generate_key()>

# Database
DATABASE_URL=<connection-string>

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

### Optional Security Variables
```bash
# HTTPS
FORCE_HTTPS=true
COOKIE_SECURE=true

# Rate Limiting
WAF_MAX_BODY_BYTES=1048576

# Logging
LOG_LEVEL=INFO
LOG_FILE=backend.log

# Monitoring
PROMETHEUS_PORT=9090
```

## Generating Secure Keys

### JWT Secret
```python
import secrets
print(secrets.token_urlsafe(32))
```

### Fernet Key
```python
from cryptography.fernet import Fernet
print(Fernet.generate_key().decode())
```

## Security Best Practices

### Deployment Checklist
- [ ] Change all default secrets
- [ ] Enable HTTPS (FORCE_HTTPS=true)
- [ ] Enable secure cookies (COOKIE_SECURE=true)
- [ ] Use strong DATABASE_URL with TLS
- [ ] Set restrictive CORS_ORIGINS
- [ ] Configure proper LOG_LEVEL
- [ ] Set up log rotation
- [ ] Enable rate limiting
- [ ] Review and update blocked user agents
- [ ] Set up monitoring/alerting
- [ ] Regular dependency updates
- [ ] Database backups configured

### Development vs Production

#### Development
- DEBUG=true
- FORCE_HTTPS=false
- COOKIE_SECURE=false
- LOG_LEVEL=DEBUG
- Loose CORS_ORIGINS (localhost)

#### Production
- DEBUG=false
- FORCE_HTTPS=true
- COOKIE_SECURE=true
- LOG_LEVEL=WARNING or ERROR
- Strict CORS_ORIGINS (your domains only)
- Strong database with TLS
- Separate secrets (never reuse dev secrets)

## Security Limitations & Recommendations

### Current Limitations
1. **No Account Lockout**: Implement after N failed login attempts
2. **No Password Reset Flow**: Email-based reset not implemented
3. **No Email Verification**: Users can register without verification
4. **No API Key Management**: For programmatic access
5. **Basic WAF**: Not a replacement for enterprise WAF solutions
6. **No DDoS Protection**: Implement at infrastructure level
7. **No Database Encryption at Rest**: Depends on database configuration
8. **No File Upload Security**: If you add file uploads, implement scanning

### Recommended Additions
1. **Account Security**:
   - Account lockout mechanism
   - Password reset via email
   - Email verification on registration
   - Session timeout with inactivity detection

2. **Enhanced Monitoring**:
   - Real-time intrusion detection
   - Anomaly detection
   - Security information and event management (SIEM)
   - Automated alerting

3. **Infrastructure**:
   - Web Application Firewall (AWS WAF, Cloudflare, etc.)
   - DDoS protection
   - CDN with security features
   - Container scanning (if using Docker)

4. **Compliance**:
   - GDPR compliance measures
   - Data retention policies
   - Privacy policy
   - Terms of service

5. **Advanced Features**:
   - IP whitelisting/blacklisting
   - Geofencing
   - Device fingerprinting
   - Behavioral analytics

## Incident Response

### Security Event Checklist
1. Check logs for attack patterns
2. Identify affected accounts
3. Revoke compromised tokens
4. Reset affected passwords
5. Update WAF rules if needed
6. Notify affected users
7. Document incident
8. Review and improve security

### Log Locations
- Application logs: `backend.log`
- Security events: Filtered by log level WARNING/ERROR
- Access logs: Web server logs (nginx/apache)

## Testing Security

### Manual Testing
```bash
# Test authentication
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"SecureP@ssw0rd123"}'

# Test rate limiting
for i in {1..10}; do curl http://localhost:8000/api/stories/create; done

# Test WAF
curl "http://localhost:8000/api/stories?id=1' OR '1'='1"
```

### Automated Testing
- Use OWASP ZAP for security scanning
- Use `safety` for dependency vulnerability scanning
- Use `bandit` for Python security linting

## Support & Updates

### Dependency Management
```bash
# Check for vulnerabilities
pip install safety
safety check

# Update dependencies
pip install --upgrade -r requirements.txt
```

### Security Updates
- Monitor CVE databases for dependencies
- Subscribe to security advisories
- Regular dependency updates (monthly minimum)
- Test updates in staging environment first

## Contact

For security issues or questions:
- Review this documentation
- Check application logs
- Consult OWASP guidelines
- Consider hiring security professionals for audits
