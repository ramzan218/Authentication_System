import logging
import os
import sys

import uvicorn
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.base import BaseHTTPMiddleware

from core.config import settings
from db.database import create_tables
from models.audit import AuditLog  # Register AuditLog model
from routers import job, story, admin  # Import admin router

# Optional imports (guarded)
try:
    from slowapi import Limiter
    from slowapi.middleware import SlowAPIMiddleware
    from slowapi.util import get_remote_address
except Exception:
    Limiter = None
    SlowAPIMiddleware = None

# add import for per-user key
from core.deps import get_rate_limit_key

try:
    from prometheus_client import start_http_server
except Exception:
    start_http_server = None

create_tables()

# required envs - fail-fast to avoid insecure default run
REQUIRED_ENVS = ["DATABASE_URL", "JWT_SECRET", "FERNET_KEY"]
missing = [e for e in REQUIRED_ENVS if not os.getenv(e)]
if missing:
    raise RuntimeError(f"Missing required environment variables: {', '.join(missing)}")

app = FastAPI(
    title="Choose Your Own Adventure Game API",
    description="api to generate cool stories",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    redirect_slashes=False,  # Prevent 307 redirects that lose POST body data
)

# HTTPS redirect (enable only when reverse-proxy TLS present)
if os.getenv("FORCE_HTTPS", "false").lower() in ("true", "1", "yes"):
    app.add_middleware(HTTPSRedirectMiddleware)

# Strict CORS (explicit origins only)
_allowed = os.getenv("CORS_ORIGINS", "http://localhost:3000")
allow_origins = [o.strip() for o in _allowed.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

# Rate limiter init
if Limiter is not None and SlowAPIMiddleware is not None:
    limiter = Limiter(key_func=get_rate_limit_key)
    app.state.limiter = limiter
    app.add_middleware(SlowAPIMiddleware)

# Basic WAF + request size protection (inline middleware)
from core.waf import waf_middleware

app.middleware("http")(waf_middleware)

# Security headers and HSTS
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response: Response = await call_next(request)
    # HSTS
    if os.getenv("FORCE_HTTPS", "false").lower() in ("true", "1", "yes"):
        response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains; preload"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'self'"
    return response

# Structured logging
logger = logging.getLogger("backend")
logger.setLevel(os.getenv("LOG_LEVEL", "INFO"))
file_handler = logging.FileHandler(os.getenv("LOG_FILE", "backend.log"))
file_handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
logger.addHandler(file_handler)
console = logging.StreamHandler(sys.stdout)
console.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
logger.addHandler(console)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled exception: %s %s", request.method, request.url, exc_info=exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})

# Optional Prometheus metrics
PROM_PORT = os.getenv("PROMETHEUS_PORT")
if PROM_PORT and start_http_server:
    try:
        start_http_server(int(PROM_PORT))
        logger.info("Prometheus metrics exposed on port %s", PROM_PORT)
    except Exception:
        logger.exception("Failed to start Prometheus HTTP server")

# register routers
try:
    from routers import auth as auth_router
except Exception:
    auth_router = None

if auth_router is not None:
    app.include_router(auth_router.router, prefix=settings.API_PREFIX)
app.include_router(story.router, prefix=settings.API_PREFIX)
app.include_router(job.router, prefix=settings.API_PREFIX)
app.include_router(admin.router, prefix=settings.API_PREFIX)  # Honeytoken Router

# Mount static files for AI-generated images
from pathlib import Path
static_dir = Path("static")
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")
logger.info("Static files mounted at /static")

if __name__ == "__main__":
    # SSL/TLS Configuration for HTTPS
    ssl_keyfile = None
    ssl_certfile = None
    
    if os.getenv("FORCE_HTTPS", "false").lower() in ("true", "1", "yes"):
        ssl_keyfile = os.getenv("SSL_KEYFILE", "ssl/key.pem")
        ssl_certfile = os.getenv("SSL_CERTFILE", "ssl/cert.pem")
        
        # Check if SSL certificates exist
        if not os.path.exists(ssl_keyfile) or not os.path.exists(ssl_certfile):
            logger.error("FORCE_HTTPS is enabled but SSL certificates not found!")
            logger.error(f"Expected: {ssl_keyfile} and {ssl_certfile}")
            logger.error("Run: python scripts/generate_ssl.py")
            sys.exit(1)
        
        logger.info("Starting server with HTTPS enabled")
        logger.info(f"SSL Certificate: {ssl_certfile}")
        logger.info(f"SSL Key: {ssl_keyfile}")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000")),
        reload=True,
        ssl_keyfile=ssl_keyfile,
        ssl_certfile=ssl_certfile,
    )