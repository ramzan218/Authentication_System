"""
Context-Aware Output Encoding
Prevents XSS by encoding output based on context (HTML, JS, URL, etc.)
"""
import html
import json
import urllib.parse
import re
from typing import Dict, Any


class OutputEncoder:
    """Context-aware output encoding to prevent XSS"""
    
    @staticmethod
    def html_encode(text: str) -> str:
        """
        Encode text for safe display in HTML context
        Converts <, >, &, ", ' to HTML entities
        """
        if not text:
            return ""
        return html.escape(text, quote=True)
    
    @staticmethod
    def html_attribute_encode(text: str) -> str:
        """
        Encode text for use in HTML attributes
        More strict than html_encode
        """
        if not text:
            return ""
        # Encode all non-alphanumeric characters
        safe_text = ""
        for char in text:
            if char.isalnum() or char in ('-', '_'):
                safe_text += char
            else:
                safe_text += f"&#{ord(char)};"
        return safe_text
    
    @staticmethod
    def javascript_encode(text: str) -> str:
        """
        Encode text for use in JavaScript context
        Escapes quotes, backslashes, and control characters
        """
        if not text:
            return ""
        
        # Replace dangerous characters
        replacements = {
            '\\': '\\\\',
            '"': '\\"',
            "'": "\\'",
            '\n': '\\n',
            '\r': '\\r',
            '\t': '\\t',
            '<': '\\x3C',  # Prevent </script> injection
            '>': '\\x3E',
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        return text
    
    @staticmethod
    def url_encode(text: str) -> str:
        """
        Encode text for use in URL parameters
        """
        if not text:
            return ""
        return urllib.parse.quote(text, safe='')
    
    @staticmethod
    def json_encode(data: Any) -> str:
        """
        Safely encode data as JSON
        Prevents JSON injection attacks
        """
        # Use json.dumps which properly escapes strings
        return json.dumps(data, ensure_ascii=True)
    
    @staticmethod
    def css_encode(text: str) -> str:
        """
        Encode text for use in CSS context
        """
        if not text:
            return ""
        
        # Only allow alphanumeric and specific safe characters
        safe_text = ""
        for char in text:
            if char.isalnum() or char in ('-', '_', ' '):
                safe_text += char
            else:
                # Encode as CSS hex escape
                safe_text += f"\\{ord(char):04x} "
        
        return safe_text
    
    @staticmethod
    def sql_encode(text: str) -> str:
        """
        Encode text for safe use in SQL
        NOTE: This is a fallback - always use parameterized queries!
        """
        if not text:
            return ""
        
        # Escape single quotes (basic protection)
        text = text.replace("'", "''")
        
        # Remove other dangerous characters
        dangerous = ['--', ';', '/*', '*/']
        for danger in dangerous:
            text = text.replace(danger, '')
        
        return text
    
    @staticmethod
    def xml_encode(text: str) -> str:
        """
        Encode text for use in XML
        """
        if not text:
            return ""
        
        replacements = {
            '<': '&lt;',
            '>': '&gt;',
            '&': '&amp;',
            '"': '&quot;',
            "'": '&apos;',
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        return text
    
    @staticmethod
    def strip_html_tags(text: str) -> str:
        """
        Remove ALL HTML tags from text
        Most aggressive sanitization
        """
        if not text:
            return ""
        
        # Remove all HTML tags
        clean = re.sub(r'<[^>]+>', '', text)
        
        # Decode HTML entities
        clean = html.unescape(clean)
        
        return clean
    
    @staticmethod
    def safe_filename(filename: str) -> str:
        """
        Encode filename to prevent directory traversal
        """
        if not filename:
            return "file"
        
        # Remove path separators
        safe = filename.replace('/', '_').replace('\\', '_')
        
        # Remove dots except for extension
        parts = safe.rsplit('.', 1)
        if len(parts) == 2:
            name, ext = parts
            name = name.replace('.', '_')
            safe = f"{name}.{ext}"
        else:
            safe = safe.replace('.', '_')
        
        # Remove special characters
        safe = re.sub(r'[^a-zA-Z0-9._-]', '_', safe)
        
        # Limit length
        if len(safe) > 255:
            safe = safe[:255]
        
        return safe


class ContentSecurityPolicy:
    """Generate Content Security Policy headers"""
    
    @staticmethod
    def generate_csp_header(
        allow_inline_scripts: bool = False,
        allow_inline_styles: bool = False,
        allowed_domains: list = None
    ) -> str:
        """
        Generate a Content Security Policy header
        
        Args:
            allow_inline_scripts: Allow inline <script> tags (not recommended)
            allow_inline_styles: Allow inline styles
            allowed_domains: List of allowed external domains
        
        Returns:
            CSP header string
        """
        policies = []
        
        # Default source
        policies.append("default-src 'self'")
        
        # Scripts
        script_src = ["'self'"]
        if allow_inline_scripts:
            script_src.append("'unsafe-inline'")
        if allowed_domains:
            script_src.extend(allowed_domains)
        policies.append(f"script-src {' '.join(script_src)}")
        
        # Styles
        style_src = ["'self'"]
        if allow_inline_styles:
            style_src.append("'unsafe-inline'")
        policies.append(f"style-src {' '.join(style_src)}")
        
        # Images
        policies.append("img-src 'self' data: https:")
        
        # Fonts
        policies.append("font-src 'self' data:")
        
        # Objects (Flash, etc.)
        policies.append("object-src 'none'")
        
        # Base URI (prevents <base> tag injection)
        policies.append("base-uri 'self'")
        
        # Form action
        policies.append("form-action 'self'")
        
        # Frame ancestors (prevents clickjacking)
        policies.append("frame-ancestors 'none'")
        
        return "; ".join(policies)


# Singleton instance
_encoder = OutputEncoder()

def get_output_encoder() -> OutputEncoder:
    """Get the output encoder singleton"""
    return _encoder
