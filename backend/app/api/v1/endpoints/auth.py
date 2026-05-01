"""Authentication endpoints for IoT SaaS Platform."""

from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.auth import authenticate_user, create_access_token
from app.core.database import get_db_session
from app.models.user import User as UserModel
from app.schemas.auth import Token, UserCreate
from app.schemas.user import UserResponse
from app.services.user_service import UserService

router = APIRouter()


@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Authenticate user and return JWT token.
    
    - **username**: User email or username
    - **password**: User password
    - **grant_type**: Must be "password"
    
    Returns access token and refresh token.
    """
    user = await authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=15)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": 900,
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role
        }
    }


@router.post("/register", response_model=UserResponse)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Register new user account.
    
    - **email**: User email address
    - **password**: User password (min 8 characters)
    - **full_name**: User full name
    - **organization_id**: Organization ID (optional)
    
    Returns created user information.
    """
    user_service = UserService(db)
    
    # Check if user already exists
    existing_user = await user_service.get_by_email(user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    user = await user_service.create(user_data)
    return user


@router.post("/refresh")
async def refresh_token(
    current_user: UserModel = Depends(get_current_user)
):
    """
    Refresh JWT token.
    
    Requires valid JWT token in Authorization header.
    Returns new access token.
    """
    access_token_expires = timedelta(minutes=15)
    access_token = create_access_token(
        data={"sub": current_user.email}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": 900,
        "user": {
            "id": current_user.id,
            "email": current_user.email,
            "full_name": current_user.full_name,
            "role": current_user.role
        }
    }


@router.get("/me")
async def get_user_profile(
    current_user: UserModel = Depends(get_current_user)
):
    """
    Get current user information.
    
    Requires valid JWT token in Authorization header.
    Returns user profile information.
    """
    return current_user


@router.post("/logout")
async def logout_user(
    current_user: UserModel = Depends(get_current_user)
):
    """
    Logout user and invalidate token.
    
    Requires valid JWT token in Authorization header.
    In production, add token to blacklist.
    """
    # TODO: Add token to Redis blacklist
    return {"message": "Successfully logged out"}
