"""
Enhanced Web Application Firewall with OWASP Core Rule Set
Comprehensive protection against web attacks
"""
import logging
import os
import re
from fast api import HTTPException, Request

logger = logging.getLogger("backend.waf_enhanced")

# OWASP CRS - Blocked User Agents (Scanners/Bots)
BLOCKED_USER_AGENTS = {
    "sqlmap", "nikto", "acunetix", "nmap", "masscan", 
    "nessus", "burp", "metasploit", "havij", "pangolin",
    "w3af", "webscarab", "dirbuster", "ZmEu"
}

# OWASP CRS - Sensitive Paths
BLOCKED_PATHS = {
    "/.env", "/phpmyadmin", "/wp-admin", "/.git", 
    "/.htaccess", "/web.config", "/config.php", "/admin.php",
    "/phpinfo.php", "/test.php", "/backup", "/.svn"
}

# OWASP CRS - SQL Injection Patterns
SQL_INJECTION_PATTERNS = [
    r"(\bunion\b.*\bselect\b)",
    r"(\bselect\b.*\bfrom\b)",
    r"(;\s*drop\s+table)",
    r"(;\s*delete\s+from)",
    r"(;\s*insert\s+into)",
    r"(;\s*update\s+.*\bset\b)",
    r"('|\")(\s*or\s*.*=.*)",
    r"(--|\\#|\\/\\*)",
    r"(\\bexec\\b.*\\()",
    r"(\\bexecute\\b.*\\()",
    r"(\\bsleep\\()",
    r"(\\bbenchmark\\()",
    r"(\\bwaitfor\\b.*\\bdelay\\b)",
]

# OWASP CRS - XSS Patterns
XSS_PATTERNS = [
    r"(<script[^>]*>.*?</script>)",
    r"(javascript:)",
    r"(onerror\\s*=)",
    r"(onload\\s*=)",
    r"(onclick\\s*=)",
    r"(onmouseover\\s*=)",
    r"(<iframe)",
    r"(<object)",
    r"(<embed)",
    r"(eval\\s*\\()",
    r"(alert\\s*\\()",
]

# OWASP CRS - Command Injection
COMMAND_INJECTION_PATTERNS = [
    r"(;\\s*\\bcat\\b)",
    r"(;\\s*\\bls\\b)",
    r"(;\\s*\\bwhoami\\b)",
    r"(\\|\\s*\\bcurl\\b)",
    r"(\\|\\s*\\bwget\\b)",
    r"(`.*`)",
    r"(\\$\\(.*\\))",
    r"(;\\s*\\brm\\b)",
]

# Path Traversal
PATH_TRAVERSAL_PATTERNS = [
    r"\\.\\./",
    r"%2e%2e",
    r"(/etc/passwd)",
    r"(/etc/shadow)",
    r"(c:\\\\windows)",
]


class EnhancedWAF:
    """Enhanced Web Application Firewall"""
    
    @staticmethod
    async def inspect_request(request: Request):
        """
        Main request inspection function
        Returns: None if safe, raises HTTPException if threat detected
        """
        client_ip = request.client.host if request.client else "unknown"
        
        # Run all checks
        EnhancedWAF._check_user_agent(request, client_ip)
        EnhancedWAF._check_paths(request, client_ip)
        EnhancedWAF._check_sql_injection(request, client_ip)
        EnhancedWAF._check_xss(request, client_ip)
        EnhancedWAF._check_command_injection(request, client_ip)
        EnhancedWAF._check_path_traversal(request, client_ip)
        EnhancedWAF._check_request_size(request, client_ip)
    
    @staticmethod
    def _check_user_agent(request: Request, client_ip: str):
        ua = (request.headers.get("user-agent") or "").lower()
        for blocked in BLOCKED_USER_AGENTS:
            if blocked in ua:
                logger.critical(f"WAF BLOCK: Malicious UA '{ua}' from {client_ip}")
                raise HTTPException(403, "Forbidden")
    
    @staticmethod
    def _check_paths(request: Request, client_ip: str):
        path = request.url.path.lower()
        for blocked in BLOCKED_PATHS:
            if blocked in path:
                logger.critical(f"WAF BLOCK: Sensitive path '{path}' from {client_ip}")
                raise HTTPException(403, "Forbidden")
    
    @staticmethod
    def _check_sql_injection(request: Request, client_ip: str):
        query = str(request.url.query).lower()
        if query:
            for pattern in SQL_INJECTION_PATTERNS:
                if re.search(pattern, query, re.IGNORECASE):
                    logger.critical(f"WAF BLOCK: SQLi in query from {client_ip}")
                    raise HTTPException(403, "Forbidden")
    
    @staticmethod
    def _check_xss(request: Request, client_ip: str):
        query = str(request.url.query).lower()
        if query:
            for pattern in XSS_PATTERNS:
                if re.search(pattern, query, re.IGNORECASE):
                    logger.critical(f"WAF BLOCK: XSS in query from {client_ip}")
                    raise HTTPException(403, "Forbidden")
    
    @staticmethod
    def _check_command_injection(request: Request, client_ip: str):
        query = str(request.url.query).lower()
        if query:
            for pattern in COMMAND_INJECTION_PATTERNS:
                if re.search(pattern, query, re.IGNORECASE):
                    logger.critical(f"WAF BLOCK: Command injection from {client_ip}")
                    raise HTTPException(403, "Forbidden")
    
    @staticmethod
    def _check_path_traversal(request: Request, client_ip: str):
        url = str(request.url).lower()
        for pattern in PATH_TRAVERSAL_PATTERNS:
            if re.search(pattern, url, re.IGNORECASE):
                logger.critical(f"WAF BLOCK: Path traversal from {client_ip}")
                raise HTTPException(403, "Forbidden")
    
    @staticmethod
    def _check_request_size(request: Request, client_ip: str):
        content_length = request.headers.get("content-length")
        if content_length:
            try:
                max_size = int(os.getenv("WAF_MAX_BODY_BYTES", "1048576"))
                if int(content_length) > max_size:
                    logger.warning(f"WAF BLOCK: Oversized request from {client_ip}")
                    raise HTTPException(413, "Payload too large")
            except ValueError:
                raise HTTPException(400, "Bad Request")


async def enhanced_waf_middleware(request: Request, call_next):
    """
    Middleware wrapper for Enhanced WAF
    """
    await EnhancedWAF.inspect_request(request)
    return await call_next(request)
