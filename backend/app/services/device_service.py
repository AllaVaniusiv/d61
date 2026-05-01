"""
Device service for IoT SaaS Platform

Business logic for device management,
registration, and monitoring.
"""

from typing import List, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, delete, and_

from app.models.device import Device
from app.schemas.device import DeviceCreate, DeviceUpdate


class DeviceService:
    """Service for device management operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_by_id(self, device_id: int) -> Optional[Device]:
        """
        Get device by database ID.
        
        Args:
            device_id: Device database ID
            
        Returns:
            Device: Device object or None
        """
        result = await self.db.execute(
            select(Device).where(Device.id == device_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_device_id(self, device_id: str) -> Optional[Device]:
        """
        Get device by device identifier.
        
        Args:
            device_id: Device identifier
            
        Returns:
            Device: Device object or None
        """
        result = await self.db.execute(
            select(Device).where(Device.device_id == device_id)
        )
        return result.scalar_one_or_none()
    
    async def get_user_devices(
        self, 
        user_id: int,
        skip: int = 0,
        limit: int = 100,
        organization_id: Optional[int] = None,
        device_type: Optional[str] = None,
        status: Optional[str] = None
    ) -> List[Device]:
        """
        Get devices for a specific user.
        
        Args:
            user_id: User ID
            skip: Number of devices to skip
            limit: Maximum number of devices to return
            organization_id: Filter by organization
            device_type: Filter by device type
            status: Filter by status
            
        Returns:
            List[Device]: List of devices
        """
        query = select(Device).where(Device.owner_id == user_id)
        
        if organization_id:
            query = query.where(Device.organization_id == organization_id)
        
        if device_type:
            query = query.where(Device.device_type == device_type)
        
        if status:
            query = query.where(Device.status == status)
        
        query = query.offset(skip).limit(limit).order_by(Device.created_at.desc())
        
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def get_user_device(self, device_id: str, user_id: int) -> Optional[Device]:
        """
        Get device by ID and user.
        
        Args:
            device_id: Device identifier
            user_id: User ID
            
        Returns:
            Device: Device object or None
        """
        result = await self.db.execute(
            select(Device).where(
                and_(
                    Device.device_id == device_id,
                    Device.owner_id == user_id
                )
            )
        )
        return result.scalar_one_or_none()
    
    async def create(self, device_data: DeviceCreate, owner_id: int) -> Device:
        """
        Create new device.
        
        Args:
            device_data: Device creation data
            owner_id: Owner user ID
            
        Returns:
            Device: Created device object
        """
        db_device = Device(
            device_id=device_data.device_id,
            name=device_data.name,
            device_type=device_data.device_type,
            location=device_data.location,
            metadata_json=device_data.metadata or {},
            owner_id=owner_id,
            status="offline",
            is_active=True
        )
        
        self.db.add(db_device)
        await self.db.commit()
        await self.db.refresh(db_device)
        
        return db_device
    
    async def update(self, device_id: str, device_data: DeviceUpdate) -> Optional[Device]:
        """
        Update device information.
        
        Args:
            device_id: Device identifier
            device_data: Update data
            
        Returns:
            Device: Updated device or None
        """
        update_data = device_data.dict(exclude_unset=True)
        
        if not update_data:
            return await self.get_by_device_id(device_id)
        
        await self.db.execute(
            update(Device)
            .where(Device.device_id == device_id)
            .values(**update_data)
        )
        await self.db.commit()
        
        return await self.get_by_device_id(device_id)
    
    async def update_status(self, device_id: str, status: str) -> bool:
        """
        Update device status.
        
        Args:
            device_id: Device identifier
            status: New status
            
        Returns:
            bool: True if successful
        """
        result = await self.db.execute(
            update(Device)
            .where(Device.device_id == device_id)
            .values(status=status)
        )
        await self.db.commit()
        
        return result.rowcount > 0
    
    async def delete(self, device_id: str) -> bool:
        """
        Delete device.
        
        Args:
            device_id: Device identifier
            
        Returns:
            bool: True if successful
        """
        result = await self.db.execute(
            delete(Device).where(Device.device_id == device_id)
        )
        await self.db.commit()
        
        return result.rowcount > 0
    
    async def count_user_devices(self, user_id: int) -> int:
        """
        Count devices for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            int: Number of devices
        """
        result = await self.db.execute(
            select(Device).where(Device.owner_id == user_id)
        )
        return len(result.scalars().all())
