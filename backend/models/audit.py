from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime
from db.database import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_email = Column(String, index=True, nullable=True)
    action = Column(String, nullable=False)  # e.g., "LOGIN_FAILED", "INTRUSION_DETECTED"
    resource = Column(String, nullable=True) # e.g., "/api/admin"
    ip_address = Column(String, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    severity = Column(String, default="INFO") # INFO, WARNING, CRITICAL
