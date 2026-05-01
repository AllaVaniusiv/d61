"""
User schemas for IoT SaaS Platform

Pydantic models for user data validation and serialization.
"""

from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class UserBase(BaseModel):
    """Base user schema."""
    email: EmailStr = Field(..., description="User email address")
    full_name: str = Field(..., min_length=2, description="User full name")
    role: str = Field(default="user", description="User role")
    is_active: bool = Field(default=True, description="User active status")


class UserCreate(BaseModel):
    """Schema for user creation."""
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=8, description="User password")
    full_name: str = Field(..., min_length=2, description="User full name")
    organization_id: Optional[int] = Field(None, description="Organization ID")


class UserUpdate(BaseModel):
    """Schema for user update."""
    full_name: Optional[str] = Field(None, min_length=2, description="User full name")
    role: Optional[str] = Field(None, description="User role")
    is_active: Optional[bool] = Field(None, description="User active status")


class UserResponse(BaseModel):
    """Schema for user response."""
    id: int
    email: str
    full_name: str
    role: str
    organization_id: Optional[int]
    is_active: bool
    created_at: str
    last_login: Optional[str]
    
    class Config:
        from_attributes = True


class UserInDB(UserBase):
    """Schema for user in database."""
    id: int
    hashed_password: str
    organization_id: Optional[int]
    created_at: str
    last_login: Optional[str]
    
    class Config:
        from_attributes = True
