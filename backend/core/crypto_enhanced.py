"""
Enhanced Cryptography Module
- Secrets rotation
- Key derivation
- Secure random generation
- Data encryption utilities
"""
import os
import secrets
import hashlib
from datetime import datetime, timedelta
from typing import Optional
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
import logging

logger = logging.getLogger("backend.crypto_enhanced")


class SecretRotation:
    """Manages rotation of cryptographic secrets"""
    
    # Track when secrets were last rotated
    _rotation_log = {}
    
    @classmethod
    def should_rotate(cls, secret_name: str, max_age_days: int = 90) -> bool:
        """Check if a secret should be rotated"""
        if secret_name not in cls._rotation_log:
            return True
        
        last_rotation = cls._rotation_log[secret_name]
        age = datetime.utcnow() - last_rotation
        
        return age.days >= max_age_days
    
    @classmethod
    def record_rotation(cls, secret_name: str):
        """Record that a secret was rotated"""
        cls._rotation_log[secret_name] = datetime.utcnow()
        logger.info(f"Secret rotated: {secret_name}")
    
    @classmethod
    def generate_new_jwt_secret(cls) -> str:
        """Generate a new JWT signing key"""
        return secrets.token_urlsafe(64)
    
    @classmethod
    def generate_new_fernet_key(cls) -> bytes:
        """Generate a new Fernet encryption key"""
        return Fernet.generate_key()


class DataEncryption:
    """Utilities for encrypting sensitive data"""
    
    @staticmethod
    def derive_key_from_password(password: str, salt: bytes = None) -> tuple[bytes, bytes]:
        """
        Derive an encryption key from a password using PBKDF2
        Returns: (key, salt)
        """
        if salt is None:
            salt = os.urandom(16)
        
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = kdf.derive(password.encode())
        return key, salt
    
    @staticmethod
    def encrypt_sensitive_field(data: str, key: bytes) -> str:
        """Encrypt a sensitive field (e.g., email, phone)"""
        f = Fernet(key)
        encrypted = f.encrypt(data.encode())
        return encrypted.decode()
    
    @staticmethod
    def decrypt_sensitive_field(encrypted_data: str, key: bytes) -> str:
        """Decrypt a sensitive field"""
        f = Fernet(key)
        decrypted = f.decrypt(encrypted_data.encode())
        return decrypted.decode()


class SecureRandom:
    """Cryptographically secure random generation"""
    
    @staticmethod
    def generate_token(length: int = 32) -> str:
        """Generate a secure random token"""
        return secrets.token_urlsafe(length)
    
    @staticmethod
    def generate_api_key() -> str:
        """Generate a secure API key"""
        prefix = "sk_live_"
        random_part = secrets.token_urlsafe(40)
        return prefix + random_part
    
    @staticmethod
    def generate_session_id() -> str:
        """Generate a secure session identifier"""
        return secrets.token_hex(32)
    
    @staticmethod
    def generate_otp(length: int = 6) -> str:
        """Generate a numeric OTP"""
        return ''.join([str(secrets.randbelow(10)) for _ in range(length)])


class DataHashing:
    """Secure hashing for non-password data"""
    
    @staticmethod
    def hash_data(data: str) -> str:
        """Create a SHA-256 hash of data"""
        return hashlib.sha256(data.encode()).hexdigest()
    
    @staticmethod
    def hash_file(file_path: str) -> str:
        """Create a SHA-256 hash of a file"""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    @staticmethod
    def verify_integrity(data: str, expected_hash: str) -> bool:
        """Verify data integrity against a hash"""
        actual_hash = DataHashing.hash_data(data)
        return secrets.compare_digest(actual_hash, expected_hash)


# Singleton instances
_data_encryption = DataEncryption()
_secure_random = SecureRandom()

def get_data_encryption() -> DataEncryption:
    return _data_encryption

def get_secure_random() -> SecureRandom:
    return _secure_random
