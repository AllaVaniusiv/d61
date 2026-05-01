"""
Device management endpoints for IoT SaaS Platform

Handles device registration, management,
and monitoring operations.
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.device import DeviceCreate, DeviceUpdate, DeviceResponse
from app.services.device_service import DeviceService

router = APIRouter()


@router.get("/", response_model=List[DeviceResponse])
async def get_devices(
    skip: int = Query(0, ge=0, description="Number of devices to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of devices to return"),
    organization_id: Optional[int] = Query(None, description="Filter by organization"),
    device_type: Optional[str] = Query(None, description="Filter by device type"),
    status: Optional[str] = Query(None, description="Filter by status"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get list of devices for current user.
    
    Query parameters:
    - skip: Number of devices to skip (pagination)
    - limit: Maximum number of devices to return
    - organization_id: Filter by organization
    - device_type: Filter by device type
    - status: Filter by status (online/offline/error)
    
    Returns list of devices with pagination.
    """
    device_service = DeviceService(db)
    devices = await device_service.get_user_devices(
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        organization_id=organization_id,
        device_type=device_type,
        status=status
    )
    
    return devices


@router.post("/", response_model=DeviceResponse)
async def create_device(
    device_data: DeviceCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Register new IoT device.
    
    - **device_id**: Unique device identifier
    - **name**: Device display name
    - **device_type**: Type of device (temperature, humidity, etc.)
    - **location**: Physical location
    - **metadata**: Additional device information
    
    Returns created device information.
    """
    device_service = DeviceService(db)
    
    # Check if device already exists
    existing_device = await device_service.get_by_device_id(device_data.device_id)
    if existing_device:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Device with this ID already exists"
        )
    
    device = await device_service.create(device_data, current_user.id)
    return device


@router.get("/{device_id}", response_model=DeviceResponse)
async def get_device(
    device_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get device by ID.
    
    Path parameter:
    - device_id: Unique device identifier
    
    Returns device details if user has access.
    """
    device_service = DeviceService(db)
    device = await device_service.get_user_device(device_id, current_user.id)
    
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    return device


@router.put("/{device_id}", response_model=DeviceResponse)
async def update_device(
    device_id: str,
    device_data: DeviceUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Update device information.
    
    Path parameter:
    - device_id: Unique device identifier
    
    Body parameters:
    - name: Device display name
    - location: Physical location
    - metadata: Additional device information
    - is_active: Device active status
    
    Returns updated device information.
    """
    device_service = DeviceService(db)
    
    # Check if user owns the device
    existing_device = await device_service.get_user_device(device_id, current_user.id)
    if not existing_device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    device = await device_service.update(device_id, device_data)
    return device


@router.delete("/{device_id}")
async def delete_device(
    device_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Delete device.
    
    Path parameter:
    - device_id: Unique device identifier
    
    Returns success message if device was deleted.
    """
    device_service = DeviceService(db)
    
    # Check if user owns the device
    existing_device = await device_service.get_user_device(device_id, current_user.id)
    if not existing_device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    success = await device_service.delete(device_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete device"
        )
    
    return {"message": "Device deleted successfully"}


@router.post("/{device_id}/command")
async def send_command(
    device_id: str,
    command: dict,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Send command to device.
    
    Path parameter:
    - device_id: Unique device identifier
    
    Body parameters:
    - command: Command to send
    - parameters: Command parameters
    
    Returns command execution status.
    """
    device_service = DeviceService(db)
    
    # Check if user owns the device
    device = await device_service.get_user_device(device_id, current_user.id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    # TODO: Implement MQTT command sending
    # This would send command via MQTT to the device
    
    return {
        "message": "Command sent successfully",
        "device_id": device_id,
        "command": command,
        "timestamp": "2024-01-01T00:00:00Z"
    }
