"""
Main FastAPI application
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from prometheus_client import make_asgi_app
import structlog

from app.core.config import get_settings
from app.core.logging import setup_logging
from app.routers import (
    extractions,
    health,
    batch,
    batch_style,
    storage,
    monitoring,
    stateless_background,
    auth,
    users,
    admin,
    webhooks,
    styles,
    enhancement,
    realestate,
)
from app.core.database import init_db, close_db
from app.core.redis import init_redis, close_redis
from app.middleware.payment_security_fixed import PaymentSecurityMiddleware
from app.core.stripe_config import StripeConfig

# Setup logging
setup_logging()
logger = structlog.get_logger()

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting SmartyCrop API", version=settings.app_version)
    await init_db()
    await init_redis()

    yield

    # Shutdown
    logger.info("Shutting down SmartyCrop API")
    await close_db()
    await close_redis()


# Create FastAPI app
# Disable docs in production for security
docs_url = None if settings.environment == "production" else "/api/docs"
redoc_url = None if settings.environment == "production" else "/api/redoc"
openapi_url = None if settings.environment == "production" else "/api/openapi.json"

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    docs_url=docs_url,
    redoc_url=redoc_url,
    openapi_url=openapi_url,
    lifespan=lifespan,
)


# Add custom exception handler for HTTPException to ensure CORS headers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Custom HTTPException handler that ensures CORS headers are included"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers=exc.headers if exc.headers else {}
    )

# Add custom exception handler for validation errors
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.error(
        "Request validation error",
        path=request.url.path,
        method=request.method,
        errors=exc.errors(),
        body=str(exc.body) if hasattr(exc, "body") else None,
    )
    return JSONResponse(
        status_code=422,
        content={
            "detail": [
                {
                    "loc": err.get("loc", []),
                    "msg": str(err.get("msg", "")),
                    "type": str(err.get("type", "")),
                }
                for err in exc.errors()
            ],
            "body": str(exc.body) if hasattr(exc, "body") else None,
        },
    )


# Add middleware (in reverse order of execution)
# Payment security middleware (runs first)
try:
    stripe_config = StripeConfig()
    app.add_middleware(PaymentSecurityMiddleware, config=stripe_config)
except Exception as e:
    logger.warning(f"Payment security middleware not loaded: {str(e)}")

# Rate limiting middleware
if settings.rate_limit_enabled:
    from app.middleware.rate_limit_fixed import IPRateLimitMiddleware

    app.add_middleware(IPRateLimitMiddleware)

# GZip compression
app.add_middleware(GZipMiddleware, minimum_size=1000)

# CORS middleware (runs last, handles OPTIONS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,  # Allow credentials for authenticated requests
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],  # Expose all headers to the client
)

# Include routers
app.include_router(health.router, prefix=settings.api_v1_prefix, tags=["health"])

app.include_router(
    extractions.router, prefix=settings.api_v1_prefix, tags=["extractions"]
)

app.include_router(batch.router, prefix=settings.api_v1_prefix, tags=["batch"])
app.include_router(batch_style.router, prefix=settings.api_v1_prefix, tags=["batch-styles"])

app.include_router(storage.router, prefix=settings.api_v1_prefix, tags=["storage"])

app.include_router(
    monitoring.router, prefix=settings.api_v1_prefix, tags=["monitoring"]
)

app.include_router(
    stateless_background.router, prefix=settings.api_v1_prefix, tags=["background"]
)

# User management routers
app.include_router(auth.router, prefix=settings.api_v1_prefix, tags=["authentication"])
app.include_router(users.router, prefix=settings.api_v1_prefix, tags=["users"])
# Pricing router
from app.routers import pricing

app.include_router(pricing.router, prefix=settings.api_v1_prefix, tags=["pricing"])

# Admin management router
app.include_router(admin.router, tags=["admin"])

# Webhook routers (no auth required)
app.include_router(webhooks.router, prefix=settings.api_v1_prefix, tags=["webhooks"])

# Styles router for AI style generation
app.include_router(styles.router, prefix=settings.api_v1_prefix, tags=["styles"])

# Enhancement router for HD generation, upscaling, and restoration
app.include_router(enhancement.router, tags=["enhancement"])

# Real Estate router for property photo enhancement
app.include_router(realestate.router, tags=["real-estate"])

# Mount Prometheus metrics
if settings.prometheus_enabled:
    metrics_app = make_asgi_app()
    app.mount("/metrics", metrics_app)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "docs": "/api/docs",
    }
