import logging
import os
import re

from fastapi import HTTPException, Request

logger = logging.getLogger("backend.waf")

# Blocked patterns for common attack vectors
BLOCKED_USER_AGENTS = {"sqlmap", "nikto", "acunetix", "nmap", "masscan", "nessus", "burp"}
BLOCKED_PATHS = {"/.env", "/phpmyadmin", "/wp-admin", "/.git", "/.htaccess", "/web.config"}

# SQL Injection patterns
SQL_INJECTION_PATTERNS = [
    r"(\bunion\b.*\bselect\b)",
    r"(\bselect\b.*\bfrom\b)",
    r"(;\s*drop\s+table)",
    r"(;\s*delete\s+from)",
    r"(;\s*insert\s+into)",
    r"(;\s*update\s+.*\bset\b)",
    r"('|\")(\s*or\s*.*=.*)",
    r"(--|\#|\/\*)",
]

# XSS patterns
XSS_PATTERNS = [
    r"(<script[^>]*>.*?</script>)",
    r"(javascript:)",
    r"(onerror\s*=)",
    r"(onload\s*=)",
    r"(<iframe)",
    r"(<object)",
    r"(<embed)",
]

# Path traversal patterns
PATH_TRAVERSAL_PATTERNS = [
    r"\.\./",
    r"\.\.",
    r"%2e%2e",
    r"\.\.\\",
]


async def waf_middleware(request: Request, call_next):
    """
    Web Application Firewall middleware for basic attack prevention.
    Checks for:
    - Malicious user agents
    - Blocked paths
    - SQL injection attempts
    - XSS attempts
    - Path traversal attempts
    - Oversized requests
    """
    # Block malicious user agents
    ua = (request.headers.get("user-agent") or "").lower()
    for blocked_agent in BLOCKED_USER_AGENTS:
        if blocked_agent in ua:
            logger.warning(f"Blocked malicious user agent: {ua} from {request.client.host if request.client else 'unknown'}")
            raise HTTPException(status_code=403, detail="Forbidden")
    
    # Block access to sensitive paths
    url = str(request.url).lower()
    path = request.url.path.lower()
    for blocked_path in BLOCKED_PATHS:
        if blocked_path in path:
            logger.warning(f"Blocked access to sensitive path: {path} from {request.client.host if request.client else 'unknown'}")
            raise HTTPException(status_code=403, detail="Forbidden")
    
    # Check for path traversal attempts
    for pattern in PATH_TRAVERSAL_PATTERNS:
        if re.search(pattern, url, re.IGNORECASE):
            logger.warning(f"Path traversal attempt detected in URL: {url} from {request.client.host if request.client else 'unknown'}")
            raise HTTPException(status_code=403, detail="Forbidden")
    
    # SQL Injection detection in query parameters
    query_string = str(request.url.query).lower()
    if query_string:
        for pattern in SQL_INJECTION_PATTERNS:
            if re.search(pattern, query_string, re.IGNORECASE):
                logger.warning(f"SQL injection attempt detected in query: {query_string} from {request.client.host if request.client else 'unknown'}")
                raise HTTPException(status_code=403, detail="Forbidden")
    
    # XSS detection in query parameters
    if query_string:
        for pattern in XSS_PATTERNS:
            if re.search(pattern, query_string, re.IGNORECASE):
                logger.warning(f"XSS attempt detected in query: {query_string} from {request.client.host if request.client else 'unknown'}")
                raise HTTPException(status_code=403, detail="Forbidden")
    
    # Request size validation
    content_length = request.headers.get("content-length")
    if content_length:
        try:
            max_size = int(os.getenv("WAF_MAX_BODY_BYTES", "1048576"))  # Default 1MB
            if int(content_length) > max_size:
                logger.warning(f"Request too large: {content_length} bytes from {request.client.host if request.client else 'unknown'}")
                raise HTTPException(status_code=413, detail="Payload too large")
        except ValueError:
            logger.warning(f"Invalid content-length header from {request.client.host if request.client else 'unknown'}")
            raise HTTPException(status_code=400, detail="Bad Request")
    
    return await call_next(request)
