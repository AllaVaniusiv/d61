"""
Authentication utilities for IoT SaaS Platform

JWT token management, password hashing,
and user authentication functions.
"""

from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import get_jwt_settings, settings
from app.models.user import User
from app.schemas.auth import TokenData

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT settings
jwt_settings = get_jwt_settings()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against its hash.
    
    Args:
        plain_password: Plain text password
        hashed_password: Hashed password
        
    Returns:
        bool: True if password matches hash
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Hash a password using bcrypt.
    
    Args:
        password: Plain text password
        
    Returns:
        str: Hashed password
    """
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create JWT access token.
    
    Args:
        data: Data to encode in token
        expires_delta: Token expiration time
        
    Returns:
        str: JWT token
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=jwt_settings["access_token_expire_minutes"])
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, 
        settings.SECRET_KEY,
        algorithm=jwt_settings["algorithm"]
    )
    return encoded_jwt


async def authenticate_user(db: AsyncSession, username: str, password: str) -> Optional[User]:
    """
    Authenticate user with username and password.
    
    Args:
        db: Database session
        username: User email or username
        password: User password
        
    Returns:
        User: Authenticated user or None
    """
    from app.services.user_service import UserService
    
    user_service = UserService(db)
    user = await user_service.get_by_email(username)
    
    if not user:
        return None
    
    if not verify_password(password, user.hashed_password):
        return None
    
    # Update last login
    await user_service.update_last_login(user.id)
    
    return user


async def get_user_from_token(db: AsyncSession, token: str) -> Optional[User]:
    """Decode JWT and resolve the user from the database."""
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[jwt_settings["algorithm"]],
            options={"verify_aud": False},
        )
        email: str = payload.get("sub")
        if not email:
            return None
        token_data = TokenData(email=email)
    except JWTError:
        return None

    from app.services.user_service import UserService

    user_service = UserService(db)
    return await user_service.get_by_email(token_data.email)


def create_refresh_token(data: dict) -> str:
    """
    Create JWT refresh token.
    
    Args:
        data: Data to encode in token
        
    Returns:
        str: JWT refresh token
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=jwt_settings["refresh_token_expire_days"])
    to_encode.update({"exp": expire, "type": "refresh"})
    
    encoded_jwt = jwt.encode(
        to_encode, 
        settings.SECRET_KEY, 
        algorithm=jwt_settings["algorithm"]
    )
    return encoded_jwt
