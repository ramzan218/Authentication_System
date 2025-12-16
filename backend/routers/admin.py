from fastapi import APIRouter, Depends, Request, HTTPException
from sqlalchemy.orm import Session
from db.database import get_db
from models.audit import AuditLog
from core.deps import get_current_user
from models.user import User

router = APIRouter(prefix="/admin", tags=["admin"])

def log_security_event(db: Session, request: Request, action: str, severity: str, user_email: str = "anonymous"):
    client_ip = request.client.host
    log = AuditLog(
        user_email=user_email,
        action=action,
        resource=str(request.url),
        ip_address=client_ip,
        severity=severity
    )
    db.add(log)
    db.commit()

@router.post("/system-reset")
def fake_admin_reset(request: Request, db: Session = Depends(get_db)):
    """
    ⚠️ HONEYTOKEN ENDPOINT This is a TRAP.
    Any attempt to access this endpoint is treated as a high-confidence intrusion attempt.
    """
    # Log the intrusion attempt immediately
    log_security_event(db, request, "INTRUSION_ATTEMPT_HONEYTOKEN", "CRITICAL")
    
    # Return a generic 403 Forbidden to confuse the attacker
    # We do NOT tell them it was a trap.
    raise HTTPException(status_code=403, detail="Access denied")

@router.get("/logs")
def view_audit_logs(
    request: Request, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    """
    View security logs (For presentation demonstration).
    """
    logs = db.query(AuditLog).order_by(AuditLog.timestamp.desc()).limit(50).all()
    return logs
