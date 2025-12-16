"""
Security utility functions for input validation and sanitization.
"""
import re
from typing import Optional


def is_safe_string(text: str, max_length: int = 1000) -> bool:
    """
    Check if a string is safe from common injection attacks.
    
    Args:
        text: String to validate
        max_length: Maximum allowed length
        
    Returns:
        True if string is safe, False otherwise
    """
    if not text or len(text) > max_length:
        return False
    
    # Check for SQL injection patterns
    sql_patterns = [
        r"(\bunion\b.*\bselect\b)",
        r"(;\s*drop\s+table)",
        r"(;\s*delete\s+from)",
        r"(--|\#|\/\*)",
    ]
    
    for pattern in sql_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            return False
    
    # Check for script injection
    xss_patterns = [
        r"<script",
        r"javascript:",
        r"onerror\s*=",
        r"onload\s*=",
    ]
    
    for pattern in xss_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            return False
    
    return True


def validate_email(email: str) -> bool:
    """
    Validate email format.
    
    Args:
        email: Email address to validate
        
    Returns:
        True if valid email format, False otherwise
    """
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(email_pattern, email))


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent path traversal attacks.
    
    Args:
        filename: Filename to sanitize
        
    Returns:
        Sanitized filename
    """
    # Remove any path components
    filename = filename.split('/')[-1].split('\\')[-1]
    
    # Remove dangerous characters
    filename = re.sub(r'[^\w\s.-]', '', filename)
    
    # Limit length
    if len(filename) > 255:
        name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
        filename = name[:250] + ('.' + ext if ext else '')
    
    return filename


def mask_sensitive_data(data: str, show_chars: int = 4) -> str:
    """
    Mask sensitive data for logging purposes.
    
    Args:
        data: Data to mask
        show_chars: Number of characters to show at the end
        
    Returns:
        Masked string
    """
    if len(data) <= show_chars:
        return '*' * len(data)
    
    return '*' * (len(data) - show_chars) + data[-show_chars:]


def generate_secure_token(length: int = 32) -> str:
    """
    Generate a cryptographically secure random token.
    
    Args:
        length: Length of the token
        
    Returns:
        Secure random token
    """
    import secrets
    return secrets.token_urlsafe(length)


def validate_url(url: str) -> bool:
    """
    Validate URL format and ensure it's safe.
    
    Args:
        url: URL to validate
        
    Returns:
        True if valid and safe URL, False otherwise
    """
    # Basic URL validation
    url_pattern = r'^https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(/.*)?$'
    if not re.match(url_pattern, url):
        return False
    
    # Block localhost and private IPs in production
    blocked_patterns = [
        r'localhost',
        r'127\.0\.0\.',
        r'192\.168\.',
        r'10\.',
        r'172\.(1[6-9]|2[0-9]|3[01])\.',
    ]
    
    for pattern in blocked_patterns:
        if re.search(pattern, url, re.IGNORECASE):
            return False
    
    return True


def rate_limit_key(identifier: str, action: str) -> str:
    """
    Generate a rate limit key for tracking.
    
    Args:
        identifier: User identifier (email, IP, etc.)
        action: Action being rate limited
        
    Returns:
        Rate limit key
    """
    return f"ratelimit:{action}:{identifier}"
