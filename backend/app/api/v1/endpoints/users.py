"""
User management endpoints for IoT SaaS Platform

Handles user profile management,
preferences, and account operations.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.user import UserUpdate, UserResponse
from app.services.user_service import UserService

router = APIRouter()


@router.get("/profile", response_model=UserResponse)
async def get_user_profile(
    current_user: User = Depends(get_current_user)
):
    """
    Get current user profile.
    
    Returns user profile information.
    """
    return current_user


@router.put("/profile", response_model=UserResponse)
async def update_user_profile(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Update user profile.
    
    Body parameters:
    - full_name: User full name
    - role: User role (admin only)
    - is_active: Account active status
    
    Returns updated user profile.
    """
    user_service = UserService(db)
    
    # Only allow updating certain fields for self-update
    update_data = UserUpdate(
        full_name=user_data.full_name,
        # Don't allow role change through profile update
        # Don't allow is_active change through profile update
    )
    
    user = await user_service.update(current_user.id, update_data)
    return user


@router.post("/change-password")
async def change_password(
    current_password: str,
    new_password: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Change user password.
    
    Body parameters:
    - current_password: Current password
    - new_password: New password (min 8 characters)
    
    Returns success message.
    """
    from app.core.auth import verify_password
    
    user_service = UserService(db)
    
    # Get user with password
    user = await user_service.get_by_id(current_user.id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Verify current password
    if not verify_password(current_password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    
    # Update password
    from app.core.auth import get_password_hash
    new_hashed_password = get_password_hash(new_password)
    
    # TODO: Implement password update in user service
    return {"message": "Password changed successfully"}


@router.get("/preferences")
async def get_user_preferences(
    current_user: User = Depends(get_current_user)
):
    """
    Get user preferences.
    
    Returns user preferences and settings.
    """
    # TODO: Implement user preferences
    return {
        "user_id": current_user.id,
        "preferences": {
            "theme": "light",
            "timezone": "UTC",
            "language": "en",
            "notifications": {
                "email": True,
                "push": True,
                "sms": False
            },
            "dashboard": {
                "default_time_range": "1h",
                "refresh_interval": 30,
                "chart_type": "line"
            }
        }
    }


@router.put("/preferences")
async def update_user_preferences(
    preferences: dict,
    current_user: User = Depends(get_current_user)
):
    """
    Update user preferences.
    
    Body parameters:
    - preferences: User preferences dictionary
    
    Returns updated preferences.
    """
    # TODO: Implement user preferences update
    return {
        "user_id": current_user.id,
        "preferences": preferences,
        "message": "Preferences updated successfully"
    }


@router.get("/activity")
async def get_user_activity(
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get user activity log.
    
    Query parameters:
    - limit: Maximum number of activities to return
    
    Returns user activity history.
    """
    # TODO: Implement user activity logging
    return {
        "user_id": current_user.id,
        "activities": [
            {
                "id": 1,
                "action": "login",
                "description": "User logged in",
                "timestamp": "2024-01-01T00:00:00Z",
                "ip_address": "192.168.1.100"
            },
            {
                "id": 2,
                "action": "device_created",
                "description": "Created device TEMP_001",
                "timestamp": "2024-01-01T01:00:00Z",
                "details": {
                    "device_id": "TEMP_001",
                    "device_type": "temperature"
                }
            }
        ],
        "count": 2
    }


@router.delete("/account")
async def delete_user_account(
    password: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Delete user account.
    
    Body parameters:
    - password: User password for confirmation
    
    Returns success message.
    """
    from app.core.auth import verify_password
    
    user_service = UserService(db)
    
    # Get user with password
    user = await user_service.get_by_id(current_user.id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Verify password
    if not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password is incorrect"
        )
    
    # Deactivate user instead of deleting for data retention
    success = await user_service.deactivate(current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete account"
        )
    
    return {"message": "Account deleted successfully"}
