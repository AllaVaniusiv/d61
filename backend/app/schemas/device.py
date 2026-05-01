"""
Device schemas for IoT SaaS Platform

Pydantic models for device data validation and serialization.
"""

from typing import Dict, Optional

from pydantic import BaseModel, Field


class DeviceBase(BaseModel):
    """Base device schema."""
    device_id: str = Field(..., description="Unique device identifier")
    name: str = Field(..., min_length=1, description="Device display name")
    device_type: str = Field(..., description="Type of device")
    location: str = Field(..., description="Physical location")
    is_active: bool = Field(default=True, description="Device active status")


class DeviceCreate(BaseModel):
    """Schema for device creation."""
    device_id: str = Field(..., description="Unique device identifier")
    name: str = Field(..., min_length=1, description="Device display name")
    device_type: str = Field(..., description="Type of device")
    location: str = Field(..., description="Physical location")
    metadata: Optional[Dict] = Field(default={}, description="Additional device information")


class DeviceUpdate(BaseModel):
    """Schema for device update."""
    name: Optional[str] = Field(None, min_length=1, description="Device display name")
    location: Optional[str] = Field(None, description="Physical location")
    metadata: Optional[Dict] = Field(None, description="Additional device information")
    is_active: Optional[bool] = Field(None, description="Device active status")


class DeviceResponse(BaseModel):
    """Schema for device response."""
    id: int
    device_id: str
    name: str
    device_type: str
    location: str
    status: str
    is_active: bool
    owner_id: int
    organization_id: Optional[int]
    metadata: Dict
    last_seen: Optional[str]
    created_at: str
    updated_at: str
    
    class Config:
        from_attributes = True


class DeviceTelemetry(BaseModel):
    """Schema for device telemetry data."""
    device_id: str = Field(..., description="Device identifier")
    timestamp: str = Field(..., description="Telemetry timestamp")
    temperature: Optional[float] = Field(None, description="Temperature in Celsius")
    humidity: Optional[float] = Field(None, description="Humidity percentage")
    voltage: Optional[float] = Field(None, description="Voltage in volts")
    battery_level: Optional[int] = Field(None, description="Battery level percentage")
    signal_strength: Optional[int] = Field(None, description="Signal strength in dBm")
    cpu_usage: Optional[float] = Field(None, description="CPU usage percentage")
    memory_usage: Optional[float] = Field(None, description="Memory usage percentage")
    status: str = Field(..., description="Device status")
    metadata: Optional[Dict] = Field(default={}, description="Additional telemetry data")


class DeviceCommand(BaseModel):
    """Schema for device commands."""
    command: str = Field(..., description="Command to execute")
    parameters: Optional[Dict] = Field(default={}, description="Command parameters")
    timeout: Optional[int] = Field(default=30, description="Command timeout in seconds")


class DeviceCommandResponse(BaseModel):
    """Schema for command response."""
    device_id: str
    command: str
    status: str
    result: Optional[Dict] = None
    error: Optional[str] = None
    timestamp: str
