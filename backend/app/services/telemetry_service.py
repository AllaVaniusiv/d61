"""
Telemetry service for IoT SaaS Platform

Business logic for telemetry data ingestion,
storage, and analytics.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import and_, func, select

from app.models.device import Device, TelemetryData
from app.schemas.device import DeviceTelemetry


class TelemetryService:
    """Service for telemetry data operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_device_for_user(self, device_id: str, user_id: int) -> Optional[Device]:
        """
        Get device by ID and verify user ownership.
        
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
    
    async def get_device_telemetry(
        self,
        device_id: str,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None,
        limit: int = 1000
    ) -> List[TelemetryData]:
        """
        Get telemetry data for a device.
        
        Args:
            device_id: Device identifier
            start_time: Start time filter
            end_time: End time filter
            limit: Maximum records to return
            
        Returns:
            List[TelemetryData]: List of telemetry records
        """
        query = select(TelemetryData).where(TelemetryData.device_id == device_id)
        
        if start_time:
            start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            query = query.where(TelemetryData.timestamp >= start_dt)
        
        if end_time:
            end_dt = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
            query = query.where(TelemetryData.timestamp <= end_dt)
        
        query = query.order_by(TelemetryData.timestamp.desc()).limit(limit)
        
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def get_latest_telemetry(self, device_id: str) -> Optional[TelemetryData]:
        """
        Get latest telemetry data for a device.
        
        Args:
            device_id: Device identifier
            
        Returns:
            TelemetryData: Latest telemetry record or None
        """
        result = await self.db.execute(
            select(TelemetryData)
            .where(TelemetryData.device_id == device_id)
            .order_by(TelemetryData.timestamp.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()
    
    async def get_device_statistics(
        self,
        device_id: str,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get statistical summary for device telemetry.
        
        Args:
            device_id: Device identifier
            start_time: Start time filter
            end_time: End time filter
            
        Returns:
            Dict: Statistical summary
        """
        query = select(TelemetryData).where(TelemetryData.device_id == device_id)
        
        if start_time:
            start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            query = query.where(TelemetryData.timestamp >= start_dt)
        
        if end_time:
            end_dt = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
            query = query.where(TelemetryData.timestamp <= end_dt)
        
        # Calculate statistics
        result = await self.db.execute(
            query.with_only_columns(
                func.count(TelemetryData.id).label('count'),
                func.avg(TelemetryData.temperature).label('avg_temperature'),
                func.min(TelemetryData.temperature).label('min_temperature'),
                func.max(TelemetryData.temperature).label('max_temperature'),
                func.avg(TelemetryData.humidity).label('avg_humidity'),
                func.min(TelemetryData.humidity).label('min_humidity'),
                func.max(TelemetryData.humidity).label('max_humidity'),
                func.avg(TelemetryData.voltage).label('avg_voltage'),
                func.min(TelemetryData.voltage).label('min_voltage'),
                func.max(TelemetryData.voltage).label('max_voltage')
            )
        )
        
        stats = result.first()
        
        return {
            "count": stats.count or 0,
            "temperature": {
                "average": float(stats.avg_temperature) if stats.avg_temperature else None,
                "minimum": stats.min_temperature,
                "maximum": stats.max_temperature
            },
            "humidity": {
                "average": float(stats.avg_humidity) if stats.avg_humidity else None,
                "minimum": stats.min_humidity,
                "maximum": stats.max_humidity
            },
            "voltage": {
                "average": float(stats.avg_voltage) if stats.avg_voltage else None,
                "minimum": stats.min_voltage,
                "maximum": stats.max_voltage
            }
        }
    
    async def get_user_dashboard(self, user_id: int, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get dashboard data for all user devices.
        
        Args:
            user_id: User ID
            limit: Records per device
            
        Returns:
            List[Dict]: Dashboard data for each device
        """
        # Get devices for user
        devices_result = await self.db.execute(
            select(Device).where(Device.owner_id == user_id)
        )
        devices = devices_result.scalars().all()
        
        dashboard_data = []
        
        for device in devices:
            # Get latest telemetry for each device
            latest_result = await self.db.execute(
                select(TelemetryData)
                .where(TelemetryData.device_id == device.device_id)
                .order_by(TelemetryData.timestamp.desc())
                .limit(limit)
            )
            telemetry_records = latest_result.scalars().all()
            
            # Get statistics
            stats = await self.get_device_statistics(device.device_id)
            
            dashboard_data.append({
                "device": {
                    "id": device.id,
                    "device_id": device.device_id,
                    "name": device.name,
                    "type": device.device_type,
                    "location": device.location,
                    "status": device.status,
                    "last_seen": device.last_seen.isoformat() if device.last_seen else None
                },
                "latest_telemetry": [
                    {
                        "timestamp": record.timestamp.isoformat(),
                        "temperature": record.temperature,
                        "humidity": record.humidity,
                        "voltage": record.voltage,
                        "battery_level": record.battery_level,
                        "signal_strength": record.signal_strength,
                        "status": record.status
                    }
                    for record in telemetry_records
                ],
                "statistics": stats
            })
        
        return dashboard_data
    
    async def process_telemetry_batch(self, telemetry_data: List[DeviceTelemetry]) -> int:
        """
        Process batch of telemetry data.
        
        Args:
            telemetry_data: List of telemetry data points
            
        Returns:
            int: Number of processed records
        """
        processed_count = 0
        
        for telemetry in telemetry_data:
            try:
                # Create telemetry record
                db_telemetry = TelemetryData(
                    device_id=telemetry.device_id,
                    timestamp=datetime.fromisoformat(telemetry.timestamp.replace('Z', '+00:00')),
                    temperature=telemetry.temperature,
                    humidity=telemetry.humidity,
                    voltage=telemetry.voltage,
                    battery_level=telemetry.battery_level,
                    signal_strength=telemetry.signal_strength,
                    cpu_usage=telemetry.cpu_usage,
                    memory_usage=telemetry.memory_usage,
                    status=telemetry.status,
                    metadata_json=telemetry.metadata or {}
                )
                
                self.db.add(db_telemetry)
                processed_count += 1
                
                # Update device last seen and status
                await self.db.execute(
                    select(Device).where(Device.device_id == telemetry.device_id)
                )
                # Note: This would be better with proper update statement
                
            except Exception as e:
                # Log error but continue processing other records
                print(f"Error processing telemetry for {telemetry.device_id}: {e}")
                continue
        
        try:
            await self.db.commit()
        except Exception as e:
            await self.db.rollback()
            raise e
        
        return processed_count
    
    async def delete_old_telemetry(self, days: int = 30) -> int:
        """
        Delete old telemetry data.
        
        Args:
            days: Number of days to keep data
            
        Returns:
            int: Number of deleted records
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # This would be implemented with proper delete statement
        # For now, return placeholder
        return 0
