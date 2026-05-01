"""
IoT SaaS Platform - FastAPI Main Application

Production-ready IoT monitoring platform with:
- Multi-tenant architecture
- JWT authentication with RBAC
- Real-time telemetry ingestion
- Alert engine integration
- Comprehensive API endpoints
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from app.api.v1 import api_router
from app.config.database import close_db, init_db
from app.config.influxdb import close_influxdb, init_influxdb
from app.config.redis import close_redis, init_redis
from app.config.settings import settings

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer(),
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan manager for startup and shutdown events.
    Handles database connections, Redis, InfluxDB, and other resources.
    """
    logger.info("Starting IoT SaaS Platform...")
    
    try:
        # Initialize databases and connections
        await init_db()
        await init_redis()
        await init_influxdb()

        logger.info("IoT SaaS Platform started successfully")
        yield
        
    except Exception as e:
        logger.error("Failed to start application", error=str(e))
        raise
    
    finally:
        # Cleanup resources
        logger.info("Shutting down IoT SaaS Platform...")
        await close_db()
        await close_redis()
        await close_influxdb()
        logger.info("IoT SaaS Platform shutdown complete")


# Create FastAPI application
app = FastAPI(
    title="IoT SaaS Platform",
    description="Production-ready IoT monitoring platform with real-time telemetry and alerting",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["X-Total-Count", "X-Rate-Limit-Remaining"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.ALLOWED_HOSTS,
)


# Include API router
app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": settings.APP_NAME,
        "version": settings.VERSION,
        "description": "Production-ready IoT monitoring platform",
        "docs": "/docs",
        "api": "/api/v1",
        "status": "running"
    }


@app.get("/health", tags=["System"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "iot-saas-platform",
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "timestamp": "2024-01-01T00:00:00Z"
    }


@app.get("/api/v1/", tags=["API"])
async def api_info():
    """API information endpoint."""
    return {
        "name": settings.APP_NAME,
        "version": settings.VERSION,
        "endpoints": {
            "auth": "/api/v1/auth",
            "devices": "/api/v1/devices",
            "telemetry": "/api/v1/telemetry",
            "alerts": "/api/v1/alerts",
            "users": "/api/v1/users"
        }
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info",
    )
