from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text
from db.database import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String, nullable=False)  # e.g., "failed_login", "sql_injection_attempt"
    user_email = Column(String, index=True, nullable=True)
    ip_address = Column(String, nullable=False)
    details = Column(Text, nullable=True)  # Additional context (JSON-serializable)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
