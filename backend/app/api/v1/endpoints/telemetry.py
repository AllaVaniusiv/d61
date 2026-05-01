"""
Telemetry endpoints for IoT SaaS Platform

Handles telemetry data ingestion, retrieval,
and real-time monitoring operations.
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.device import DeviceTelemetry
from app.services.telemetry_service import TelemetryService

router = APIRouter()


@router.post("/ingest")
async def ingest_telemetry(
    telemetry_data: List[DeviceTelemetry],
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Ingest telemetry data from IoT devices.
    
    Accepts batch telemetry data from devices.
    Validates device ownership and stores data.
    
    Body parameters:
    - telemetry_data: Array of telemetry data points
    
    Returns ingestion status.
    """
    telemetry_service = TelemetryService(db)
    
    try:
        # Process telemetry data in background
        background_tasks.add_task(
            telemetry_service.process_telemetry_batch,
            telemetry_data
        )
        
        return {
            "message": "Telemetry data received for processing",
            "count": len(telemetry_data),
            "status": "accepted"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process telemetry: {str(e)}"
        )


@router.get("/devices/{device_id}")
async def get_device_telemetry(
    device_id: str,
    start_time: Optional[str] = Query(None, description="Start time (ISO 8601)"),
    end_time: Optional[str] = Query(None, description="End time (ISO 8601)"),
    limit: int = Query(1000, ge=1, le=10000, description="Maximum records to return"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get telemetry data for a specific device.
    
    Path parameters:
    - device_id: Device identifier
    
    Query parameters:
    - start_time: Start time filter (ISO 8601 format)
    - end_time: End time filter (ISO 8601 format)
    - limit: Maximum number of records to return
    
    Returns telemetry data for the device.
    """
    telemetry_service = TelemetryService(db)
    
    # Check if user owns the device
    device = await telemetry_service.get_device_for_user(device_id, current_user.id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    telemetry = await telemetry_service.get_device_telemetry(
        device_id=device_id,
        start_time=start_time,
        end_time=end_time,
        limit=limit
    )
    
    return {
        "device_id": device_id,
        "telemetry": telemetry,
        "count": len(telemetry)
    }


@router.get("/devices/{device_id}/latest")
async def get_latest_telemetry(
    device_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get latest telemetry data for a device.
    
    Path parameters:
    - device_id: Device identifier
    
    Returns the most recent telemetry data point.
    """
    telemetry_service = TelemetryService(db)
    
    # Check if user owns the device
    device = await telemetry_service.get_device_for_user(device_id, current_user.id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    latest_telemetry = await telemetry_service.get_latest_telemetry(device_id)
    
    if not latest_telemetry:
        return {
            "device_id": device_id,
            "message": "No telemetry data available"
        }
    
    return latest_telemetry


@router.get("/devices/{device_id}/stats")
async def get_device_stats(
    device_id: str,
    start_time: Optional[str] = Query(None, description="Start time (ISO 8601)"),
    end_time: Optional[str] = Query(None, description="End time (ISO 8601)"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get statistical summary of device telemetry.
    
    Path parameters:
    - device_id: Device identifier
    
    Query parameters:
    - start_time: Start time filter (ISO 8601 format)
    - end_time: End time filter (ISO 8601 format)
    
    Returns statistical summary (min, max, avg, count).
    """
    telemetry_service = TelemetryService(db)
    
    # Check if user owns the device
    device = await telemetry_service.get_device_for_user(device_id, current_user.id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    stats = await telemetry_service.get_device_statistics(
        device_id=device_id,
        start_time=start_time,
        end_time=end_time
    )
    
    return {
        "device_id": device_id,
        "statistics": stats,
        "period": {
            "start_time": start_time,
            "end_time": end_time
        }
    }


@router.get("/dashboard")
async def get_dashboard_data(
    limit: int = Query(100, ge=1, le=1000, description="Records per device"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get dashboard data for all user devices.
    
    Returns latest telemetry and statistics for all devices
    owned by the current user.
    
    Query parameters:
    - limit: Maximum records per device
    
    Returns dashboard data with device summaries.
    """
    telemetry_service = TelemetryService(db)
    dashboard_data = await telemetry_service.get_user_dashboard(
        user_id=current_user.id,
        limit=limit
    )
    
    return {
        "user_id": current_user.id,
        "dashboard": dashboard_data,
        "generated_at": "2024-01-01T00:00:00Z"
    }
