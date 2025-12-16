# cleanup revoked tokens older than retention_days (default 30)
import os
from datetime import datetime, timedelta

from db.database import SessionLocal
from models.revoked_token import RevokedToken

RETENTION_DAYS = int(os.getenv("REVOKED_RETENTION_DAYS", "30"))

def cleanup():
    db = SessionLocal()
    cutoff = datetime.utcnow() - timedelta(days=RETENTION_DAYS)
    try:
        deleted = db.query(RevokedToken).filter(RevokedToken.revoked_at < cutoff).delete()
        db.commit()
        print(f"Deleted {deleted} revoked token(s) older than {RETENTION_DAYS} days")
    finally:
        db.close()

if __name__ == "__main__":
    cleanup()