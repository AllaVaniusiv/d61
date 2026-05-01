"""
Main API router for IoT SaaS Platform v1

Includes all API endpoints with proper authentication,
authorization, and error handling.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import auth, devices, telemetry, users

# Create main API router
api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(devices.router, prefix="/devices", tags=["Devices"])
api_router.include_router(telemetry.router, prefix="/telemetry", tags=["Telemetry"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])

# Root endpoint
@api_router.get("/")
async def api_root():
    """API root endpoint with version info."""
    return {
        "name": "IoT SaaS Platform API",
        "version": "1.0.0",
        "description": "Production-ready IoT monitoring platform",
        "endpoints": {
            "auth": "/auth",
            "devices": "/devices",
            "telemetry": "/telemetry",
            "users": "/users"
        }
    }
