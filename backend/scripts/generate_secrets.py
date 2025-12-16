"""
Security setup script to generate required secrets and keys.
Run this script to generate all necessary security credentials.
"""
import secrets
from cryptography.fernet import Fernet


def generate_jwt_secret(length: int = 32) -> str:
    """Generate a secure JWT secret key."""
    return secrets.token_urlsafe(length)


def generate_fernet_key() -> str:
    """Generate a Fernet encryption key."""
    return Fernet.generate_key().decode()


def main():
    print("=" * 70)
    print("Security Keys Generator")
    print("=" * 70)
    print()
    print("Copy these values to your .env file:")
    print()
    print("-" * 70)
    print()
    
    jwt_secret = generate_jwt_secret()
    print(f"JWT_SECRET={jwt_secret}")
    print()
    
    fernet_key = generate_fernet_key()
    print(f"FERNET_KEY={fernet_key}")
    print()
    
    print("-" * 70)
    print()
    print("⚠️  IMPORTANT SECURITY NOTES:")
    print()
    print("1. Keep these secrets PRIVATE - never commit to version control")
    print("2. Use different secrets for development and production")
    print("3. Store production secrets securely (e.g., secret manager)")
    print("4. Rotate secrets periodically (recommended: every 90 days)")
    print("5. If secrets are compromised, rotate immediately and revoke all tokens")
    print()
    print("=" * 70)
    print()
    
    # Additional security recommendations
    print("Additional Security Setup Recommendations:")
    print()
    print("1. Enable HTTPS in production:")
    print("   FORCE_HTTPS=true")
    print("   COOKIE_SECURE=true")
    print()
    print("2. Configure strict CORS origins:")
    print("   CORS_ORIGINS=https://yourdomain.com")
    print()
    print("3. Set up proper logging:")
    print("   LOG_LEVEL=WARNING")
    print("   LOG_FILE=/var/log/backend.log")
    print()
    print("4. Use strong database connection with TLS:")
    print("   DATABASE_URL=postgresql://user:pass@host:5432/db?sslmode=require")
    print()
    print("5. Review and update security settings in SECURITY.md")
    print()
    print("=" * 70)


if __name__ == "__main__":
    main()
