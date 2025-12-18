import logging
import os
import re

from fastapi import (
    APIRouter,
    Body,
    Cookie,
    Depends,
    HTTPException,
    Request,
    Response,
    status,
)
from pydantic import BaseModel
from sqlalchemy.orm import Session

from core import security
from core.deps import get_current_user, oauth2_scheme
from core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    decrypt_field,
    encrypt_field,
    hash_password,
    verify_password,
    verify_totp,
)
from db.database import get_db
from models.revoked_token import RevokedToken
from models.user import User
from schemas.user import Token, UserCreate, UserOut

logger = logging.getLogger("backend.auth")

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserOut)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    # password strength: min 12 chars, upper, lower, digit, special
    pw = payload.password or ""
    if len(pw) < 12 or not re.search(r"[A-Z]", pw) or not re.search(r"[a-z]", pw) or not re.search(r"\d", pw) or not re.search(r"[^\w\s]", pw):
        raise HTTPException(status_code=400, detail="Password must be >=12 chars and include upper, lower, digit and special")
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    user = User(email=payload.email, hashed_password=hash_password(payload.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    logger.info("user registered: %s", payload.email)
    return user

class LoginIn(BaseModel):
    email: str
    password: str
    mfa_token: str | None = None

@router.post("/login", response_model=Token)
def login(payload: LoginIn, request: Request, response: Response, db: Session = Depends(get_db)):
    # Get client IP
    client_ip = request.client.host if request.client else "unknown"
    
    # Import advanced security
    from core.advanced_security import AccountLockout, IPBlocker, SuspiciousActivityDetector
    from models.audit import AuditLog
    
    # Check if IP is blocked
    is_blocked, reason = IPBlocker.is_blocked(client_ip)
    if is_blocked:
        logger.critical(f"Blocked IP {client_ip} attempted login: {reason}")
        # Log to audit
        audit = AuditLog(
            event_type="blocked_ip_login_attempt",
            user_email=payload.email,
            ip_address=client_ip,
            details=f"Blocked IP attempted login. Reason: {reason}"
        )
        db.add(audit)
        db.commit()
        raise HTTPException(status_code=403, detail="Access forbidden")
    
    # Check for account lockout
    is_locked, locked_until = AccountLockout.is_locked(payload.email)
    if is_locked:
        logger.warning(f"Locked account {payload.email} login attempt from {client_ip}")
        # Log to audit
        audit = AuditLog(
            event_type="locked_account_attempt",
            user_email=payload.email,
            ip_address=client_ip,
            details=f"Account locked until {locked_until}"
        )
        db.add(audit)
        db.commit()
        raise HTTPException(
            status_code=423,  # HTTP 423 Locked
            detail=f"Account temporarily locked due to failed login attempts. Try again after {locked_until.strftime('%H:%M:%S UTC')}"
        )
    
    # Check for SQL injection or XSS attempts
    if SuspiciousActivityDetector.check_sql_injection_pattern(payload.email) or \
       SuspiciousActivityDetector.check_sql_injection_pattern(payload.password):
        logger.critical(f"SQL injection attempt from {client_ip} on login")
        IPBlocker.block_ip(client_ip, "SQL injection attempt on login", duration_hours=48)
        audit = AuditLog(
            event_type="sql_injection_attempt",
            user_email=payload.email,
            ip_address=client_ip,
            details="SQL injection pattern detected in login credentials"
        )
        db.add(audit)
        db.commit()
        raise HTTPException(status_code=400, detail="Invalid input format")
    
    # Validate credentials
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        # Record failed attempt
        AccountLockout.record_failed_login(payload.email)
        
        logger.warning(f"Failed login attempt for {payload.email} from {client_ip}")
        
        # Log to audit
        audit = AuditLog(
            event_type="failed_login",
            user_email=payload.email,
            ip_address=client_ip,
            details="Invalid credentials provided"
        )
        db.add(audit)
        db.commit()
        
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    
    # MFA verification if enabled
    if user.mfa_secret:
        try:
            secret = decrypt_field(user.mfa_secret)
        except Exception:
            raise HTTPException(status_code=500, detail="MFA secret corrupt")
        if not payload.mfa_token or not verify_totp(secret, payload.mfa_token):
            AccountLockout.record_failed_login(payload.email)
            audit = AuditLog(
                event_type="failed_mfa",
                user_email=payload.email,
                ip_address=client_ip,
                details="Invalid or missing MFA token"
            )
            db.add(audit)
            db.commit()
            raise HTTPException(status_code=403, detail="MFA required or invalid")
    
    # Successful login - reset lockout
    AccountLockout.reset_attempts(payload.email)
    
    # Generate tokens
    access_token = create_access_token({"sub": user.email})
    refresh_token = create_refresh_token({"sub": user.email})
    
    # Set secure cookie
    cookie_secure = os.getenv("COOKIE_SECURE", "true").lower() in ("true", "1", "yes")
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=cookie_secure,
        samesite="Lax",
        path="/auth/refresh",
        max_age=int(os.getenv("REFRESH_COOKIE_MAX_AGE", 60*60*24*7))
    )
    
    # Log successful login
    logger.info(f"Successful login: {payload.email} from {client_ip}")
    audit = AuditLog(
        event_type="successful_login",
        user_email=payload.email,
        ip_address=client_ip,
        details="User logged in successfully"
    )
    db.add(audit)
    db.commit()
    
    return {"access_token": access_token, "refresh_token": None, "token_type": "bearer"}

@router.post("/refresh")
def refresh_token(request: Request, refresh_token: str | None = Cookie(None), db: Session = Depends(get_db)):
    # CSRF/Origin protection: ensure request comes from allowed origin when using cookie
    allowed = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",") if o.strip()]
    origin = request.headers.get("origin") or request.headers.get("referer")
    if origin:
        # simple match: origin startswith allowed origin entries
        if not any(origin.startswith(a) for a in allowed):
            logger.warning("refresh attempted from disallowed origin: %s", origin)
            raise HTTPException(status_code=403, detail="Forbidden origin")
    if not refresh_token:
        logger.warning("missing refresh token on refresh attempt")
        raise HTTPException(status_code=401, detail="Missing refresh token")
    try:
        payload = decode_token(refresh_token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    if payload.get("typ") != "refresh":
        raise HTTPException(status_code=400, detail="Not a refresh token")
    jti = payload.get("jti")
    if db.query(RevokedToken).filter(RevokedToken.jti == jti).first():
        raise HTTPException(status_code=401, detail="Refresh token revoked")
    email = payload.get("sub")
    if not email:
        raise HTTPException(status_code=401, detail="Invalid token payload")
    new_access = create_access_token({"sub": email})
    return {"access_token": new_access, "token_type": "bearer"}

@router.post("/logout")
def logout(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        payload = decode_token(token)
    except Exception:
        logger.warning("logout with invalid token")
        raise HTTPException(status_code=401, detail="Invalid token")
    jti = payload.get("jti")
    if not jti:
        raise HTTPException(status_code=400, detail="Missing jti")
    existing = db.query(RevokedToken).filter(RevokedToken.jti == jti).first()
    if not existing:
        revoked = RevokedToken(jti=jti)
        db.add(revoked)
        db.commit()
    logger.info("user logged out: %s", payload.get("sub"))
    return {"detail": "logged out"}

@router.post("/mfa/setup")
def mfa_setup(email: str = Body(..., embed=True), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="user not found")
    secret = security.generate_totp_secret()
    user.mfa_secret = security.encrypt_field(secret)
    db.add(user)
    db.commit()
    return {"otp_uri": security.get_totp_uri(secret, user.email)}