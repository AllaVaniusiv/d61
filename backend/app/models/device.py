"""
Device model for IoT SaaS Platform

SQLAlchemy model for IoT device management
and telemetry data.
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import JSON, Boolean, Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.organization import Organization


class Device(Base):
    """Device model for IoT devices."""
    
    __tablename__ = "devices"
    
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    device_type = Column(String, nullable=False)
    location = Column(String, nullable=False)
    status = Column(String, default="offline", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    metadata_json = Column("metadata", JSON, default=dict, nullable=False)
    last_seen = Column(DateTime, nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    owner = relationship("User", back_populates="devices")
    organization = relationship("Organization", back_populates="devices")
    telemetry_data = relationship("TelemetryData", back_populates="device")
    
    def __repr__(self):
        return f"<Device(id={self.id}, device_id={self.device_id}, type={self.device_type})>"


class TelemetryData(Base):
    """Telemetry data model for IoT devices."""
    
    __tablename__ = "telemetry_data"
    
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String, ForeignKey("devices.device_id"), nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    temperature = Column(Float, nullable=True)
    humidity = Column(Float, nullable=True)
    voltage = Column(Float, nullable=True)
    battery_level = Column(Integer, nullable=True)
    signal_strength = Column(Integer, nullable=True)
    cpu_usage = Column(Float, nullable=True)
    memory_usage = Column(Float, nullable=True)
    status = Column(String, nullable=False)
    metadata_json = Column("metadata", JSON, default=dict, nullable=False)
    
    # Relationships
    device = relationship("Device", back_populates="telemetry_data")
    
    def __repr__(self):
        return f"<TelemetryData(id={self.id}, device_id={self.device_id}, timestamp={self.timestamp})>"
