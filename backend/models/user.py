from sqlalchemy import Boolean, Column, DateTime, Integer, String, func

from db.database import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    mfa_secret = Column(String, nullable=True)  # encrypted with Fernet
    created_at = Column(DateTime, server_default=func.now())