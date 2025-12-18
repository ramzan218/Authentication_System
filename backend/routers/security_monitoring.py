"""
Security Monitoring Dashboard
Provides endpoints to view security status and run scans
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from core.deps import get_current_user
from core.vulnerability_scanner import get_vulnerability_scanner
from core.crypto_enhanced import SecretRotation
from db.database import get_db
from models.user import User
from models.audit import AuditLog
from datetime import datetime, timedelta
import logging

logger = logging.getLogger("backend.security_monitoring")

router = APIRouter(
    prefix="/security",
    tags=["security_monitoring"]
)


@router.get("/status")
def get_security_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get overall security status
    NOTE: In production, restrict this to admin users only
    """
    # Count recent security events
    last_24h = datetime.utcnow() - timedelta(hours=24)
    
    failed_logins = db.query(AuditLog).filter(
        AuditLog.event_type == "failed_login",
        AuditLog.timestamp >= last_24h
    ).count()
    
    ip_bans = db.query(AuditLog).filter(
        AuditLog.event_type == "sql_injection_attempt",
        AuditLog.timestamp >= last_24h
    ).count()
    
    return {
        "status": "operational",
        "last_24_hours": {
            "failed_logins": failed_logins,
            "ip_bans": ip_bans,
        },
        "features_enabled": {
            "waf": True,
            "rate_limiting": False,  # Currently disabled
            "account_lockout": True,
            "ip_blocking": True,
            "audit_logging": True,
            "mfa_support": True,
        },
        "checked_at": datetime.utcnow().isoformat()
    }


@router.post("/scan/dependencies")
def scan_dependencies(current_user: User = Depends(get_current_user)):
    """
    Run a dependency vulnerability scan
    Requires pip-audit to be installed
    """
    scanner = get_vulnerability_scanner()
    results = scanner.scan_dependencies()
    
    return {
        "scan_type": "dependency_vulnerability",
        **results
    }


@router.get("/audit-log/recent")
def get_recent_audit_logs(
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get recent security audit logs
    """
    logs = db.query(AuditLog).order_by(
        AuditLog.timestamp.desc()
    ).limit(limit).all()
    
    return {
        "count": len(logs),
        "logs": [
            {
                "id": log.id,
                "event_type": log.event_type,
                "user_email": log.user_email,
                "ip_address": log.ip_address,
                "details": log.details,
                "timestamp": log.timestamp.isoformat()
            }
            for log in logs
        ]
    }


@router.get("/audit-log/threats")
def get_threat_logs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get logs of detected threats
    """
    threat_types = [
        "sql_injection_attempt",
        "blocked_ip_login_attempt",
        "locked_account_attempt"
    ]
    
    logs = db.query(AuditLog).filter(
        AuditLog.event_type.in_(threat_types)
    ).order_by(
        AuditLog.timestamp.desc()
    ).limit(100).all()
    
    return {
        "threat_count": len(logs),
        "threats": [
            {
                "event_type": log.event_type,
                "user_email": log.user_email,
                "ip_address": log.ip_address,
                "details": log.details,
                "timestamp": log.timestamp.isoformat()
            }
            for log in logs
        ]
    }


@router.get("/crypto/rotation-status")
def get_rotation_status(current_user: User = Depends(get_current_user)):
    """
    Check if cryptographic secrets need rotation
    """
    jwt_needs_rotation = SecretRotation.should_rotate("jwt_secret", max_age_days=90)
    fernet_needs_rotation = SecretRotation.should_rotate("fernet_key", max_age_days=90)
    
    return {
        "jwt_secret": {
            "needs_rotation": jwt_needs_rotation,
            "max_age_days": 90,
            "recommendation": "Rotate every 90 days"
        },
        "fernet_key": {
            "needs_rotation": fernet_needs_rotation,
            "max_age_days": 90,
            "recommendation": "Rotate every 90 days"
        }
    }


@router.post("/crypto/rotate-jwt")
def rotate_jwt_secret(current_user: User = Depends(get_current_user)):
    """
    Generate a new JWT secret
    WARNING: This will invalidate all existing sessions!
    """
    new_secret = SecretRotation.generate_new_jwt_secret()
    SecretRotation.record_rotation("jwt_secret")
    
    logger.critical(f"JWT secret rotated by {current_user.email}")
    
    return {
        "status": "rotated",
        "new_secret_preview": new_secret[:16] + "...",
        "warning": "All users must log in again",
        "action_required": "Update JWT_SECRET in .env file"
    }
