"""
Advanced Security Features
- IP Blocking & Banning
- Account Lockout
- CSRF Token Management
- Suspicious Activity Detection
"""
import logging
import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.orm import Session
from models.user import User

logger = logging.getLogger("backend.security")

# In-memory store for production use Redis/Memcached
FAILED_LOGIN_ATTEMPTS = {}  # email -> {count, last_attempt, locked_until}
BLOCKED_IPS = {}  # ip -> {reason, blocked_at, expires_at}
CSRF_TOKENS = {}  # token -> {user_email, created_at, expires_at}

# Configuration
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION_MINUTES = 15
CSRF_TOKEN_EXPIRY_MINUTES = 30
IP_BAN_DURATION_HOURS = 24


class AccountLockout:
    """Handles account lockout after failed login attempts"""
    
    @staticmethod
    def record_failed_login(email: str) -> dict:
        """Record a failed login attempt"""
        now = datetime.utcnow()
        
        if email not in FAILED_LOGIN_ATTEMPTS:
            FAILED_LOGIN_ATTEMPTS[email] = {
                "count": 1,
                "last_attempt": now,
                "locked_until": None
            }
        else:
            data = FAILED_LOGIN_ATTEMPTS[email]
            
            # Reset count if last attempt was more than lockout duration ago
            if data["locked_until"] and now > data["locked_until"]:
                data["count"] = 1
                data["locked_until"] = None
            else:
                data["count"] += 1
            
            data["last_attempt"] = now
            
            # Lock account if threshold exceeded
            if data["count"] >= MAX_LOGIN_ATTEMPTS:
                data["locked_until"] = now + timedelta(minutes=LOCKOUT_DURATION_MINUTES)
                logger.warning(f"Account locked for {email} due to {data['count']} failed attempts")
        
        return FAILED_LOGIN_ATTEMPTS[email]
    
    @staticmethod
    def is_locked(email: str) -> tuple[bool, Optional[datetime]]:
        """Check if account is locked"""
        if email not in FAILED_LOGIN_ATTEMPTS:
            return False, None
        
        data = FAILED_LOGIN_ATTEMPTS[email]
        locked_until = data.get("locked_until")
        
        if not locked_until:
            return False, None
        
        if datetime.utcnow() > locked_until:
            # Lock expired, reset
            data["count"] = 0
            data["locked_until"] = None
            return False, None
        
        return True, locked_until
    
    @staticmethod
    def reset_attempts(email: str):
        """Reset failed attempts (called after successful login)"""
        if email in FAILED_LOGIN_ATTEMPTS:
            FAILED_LOGIN_ATTEMPTS[email] = {
                "count": 0,
                "last_attempt": datetime.utcnow(),
                "locked_until": None
            }


class IPBlocker:
    """Manages IP blocking and banning"""
    
    @staticmethod
    def block_ip(ip: str, reason: str, duration_hours: int = IP_BAN_DURATION_HOURS):
        """Block an IP address"""
        BLOCKED_IPS[ip] = {
            "reason": reason,
            "blocked_at": datetime.utcnow(),
            "expires_at": datetime.utcnow() + timedelta(hours=duration_hours)
        }
        logger.warning(f"IP {ip} blocked: {reason}")
    
    @staticmethod
    def is_blocked(ip: str) -> tuple[bool, Optional[str]]:
        """Check if IP is blocked"""
        if ip not in BLOCKED_IPS:
            return False, None
        
        data = BLOCKED_IPS[ip]
        
        if datetime.utcnow() > data["expires_at"]:
            # Ban expired
            del BLOCKED_IPS[ip]
            return False, None
        
        return True, data["reason"]
    
    @staticmethod
    def unblock_ip(ip: str):
        """Manually unblock an IP"""
        if ip in BLOCKED_IPS:
            del BLOCKED_IPS[ip]
            logger.info(f"IP {ip} unblocked")


class CSRFProtection:
    """CSRF token management"""
    
    @staticmethod
    def generate_token(user_email: str) -> str:
        """Generate a CSRF token for a user"""
        token = secrets.token_urlsafe(32)
        CSRF_TOKENS[token] = {
            "user_email": user_email,
            "created_at": datetime.utcnow(),
            "expires_at": datetime.utcnow() + timedelta(minutes=CSRF_TOKEN_EXPIRY_MINUTES)
        }
        return token
    
    @staticmethod
    def validate_token(token: str, user_email: str) -> bool:
        """Validate a CSRF token"""
        if token not in CSRF_TOKENS:
            return False
        
        data = CSRF_TOKENS[token]
        
        # Check expiry
        if datetime.utcnow() > data["expires_at"]:
            del CSRF_TOKENS[token]
            return False
        
        # Check ownership
        if data["user_email"] != user_email:
            logger.warning(f"CSRF token mismatch: token for {data['user_email']} used by {user_email}")
            return False
        
        return True
    
    @staticmethod
    def cleanup_expired():
        """Remove expired tokens"""
        now = datetime.utcnow()
        expired = [token for token, data in CSRF_TOKENS.items() if now > data["expires_at"]]
        for token in expired:
            del CSRF_TOKENS[token]


class SuspiciousActivityDetector:
    """Detects and responds to suspicious patterns"""
    
    @staticmethod
    def check_rapid_requests(ip: str, threshold: int = 100, window_seconds: int = 60) -> bool:
        """
        Check if IP is making too many requests
        Returns True if suspicious
        """
        # This would be implemented with a sliding window counter
        # For now, this is a placeholder for future Redis integration
        return False
    
    @staticmethod
    def check_sql_injection_pattern(input_text: str) -> bool:
        """Check for SQL injection patterns"""
        dangerous_patterns = [
            "' OR '1'='1",
            "'; DROP TABLE",
            "UNION SELECT",
            "1=1--",
            "admin'--",
            "' OR 1=1#"
        ]
        
        text_upper = input_text.upper()
        for pattern in dangerous_patterns:
            if pattern.upper() in text_upper:
                logger.critical(f"SQL injection attempt detected: {input_text[:50]}")
                return True
        return False
    
    @staticmethod
    def check_xss_pattern(input_text: str) -> bool:
        """Check for XSS patterns"""
        dangerous_patterns = [
            "<script",
            "javascript:",
            "onerror=",
            "onload=",
            "<iframe"
        ]
        
        text_lower = input_text.lower()
        for pattern in dangerous_patterns:
            if pattern in text_lower:
                logger.critical(f"XSS attempt detected: {input_text[:50]}")
                return True
        return False
