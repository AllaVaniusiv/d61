"""
IoT SaaS Platform Configuration Settings

Production-ready configuration with environment-based settings,
security best practices, and comprehensive validation.
"""

import json
import os
from typing import List, Optional
from pydantic import Field, field_validator
from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings with validation and environment variable support.
    All sensitive values should be loaded from environment variables.
    """
    
    # Application Settings
    APP_NAME: str = "IoT SaaS Platform"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = Field(
        default="development",
        env="ENVIRONMENT",
        pattern="^(development|staging|production)$"
    )
    DEBUG: bool = Field(
        default=False,
        env="DEBUG"
    )
    SECRET_KEY: str = Field(
        ...,
        env="SECRET_KEY",
        min_length=32,
        description="Secret key for JWT signing and encryption"
    )
    
    # Server Settings
    HOST: str = Field(
        default="0.0.0.0",
        env="HOST"
    )
    PORT: int = Field(
        default=8000,
        env="PORT",
        ge=1,
        le=65535
    )
    WORKERS: int = Field(
        default=1,
        env="WORKERS",
        ge=1
    )
    
    # Database Settings (PostgreSQL)
    DATABASE_URL: str = Field(
        ...,
        env="DATABASE_URL",
        description="PostgreSQL connection URL"
    )
    DATABASE_POOL_SIZE: int = Field(
        default=20,
        env="DATABASE_POOL_SIZE",
        ge=1,
        le=100
    )
    DATABASE_MAX_OVERFLOW: int = Field(
        default=30,
        env="DATABASE_MAX_OVERFLOW",
        ge=0,
        le=100
    )
    
    # InfluxDB Settings (Time Series)
    INFLUXDB_URL: str = Field(
        default="http://localhost:8086",
        env="INFLUXDB_URL"
    )
    INFLUXDB_TOKEN: str = Field(
        ...,
        env="INFLUXDB_TOKEN",
        description="InfluxDB authentication token"
    )
    INFLUXDB_ORG: str = Field(
        default="iot-platform",
        env="INFLUXDB_ORG"
    )
    INFLUXDB_BUCKET: str = Field(
        default="iot_telemetry",
        env="INFLUXDB_BUCKET"
    )
    
    # Redis Settings
    REDIS_URL: str = Field(
        default="redis://localhost:6379/0",
        env="REDIS_URL"
    )
    REDIS_POOL_SIZE: int = Field(
        default=10,
        env="REDIS_POOL_SIZE",
        ge=1,
        le=50
    )
    
    # MQTT Settings
    MQTT_BROKER_HOST: str = Field(
        default="localhost",
        env="MQTT_BROKER_HOST"
    )
    MQTT_BROKER_PORT: int = Field(
        default=1883,
        env="MQTT_BROKER_PORT",
        ge=1,
        le=65535
    )
    MQTT_USERNAME: str = Field(
        default="iot-platform",
        env="MQTT_USERNAME"
    )
    MQTT_PASSWORD: str = Field(
        ...,
        env="MQTT_PASSWORD"
    )
    MQTT_TLS_ENABLED: bool = Field(
        default=False,
        env="MQTT_TLS_ENABLED"
    )
    MQTT_TLS_CA_CERT: Optional[str] = Field(
        default=None,
        env="MQTT_TLS_CA_CERT"
    )
    
    # JWT Settings
    JWT_ALGORITHM: str = Field(
        default="HS256",
        env="JWT_ALGORITHM"
    )
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=15,
        env="JWT_ACCESS_TOKEN_EXPIRE_MINUTES",
        ge=1,
        le=1440
    )
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = Field(
        default=30,
        env="JWT_REFRESH_TOKEN_EXPIRE_DAYS",
        ge=1,
        le=365
    )
    JWT_ISSUER: str = Field(
        default="iot-saas-platform",
        env="JWT_ISSUER"
    )
    JWT_AUDIENCE: str = Field(
        default="iot-platform-users",
        env="JWT_AUDIENCE"
    )
    
    # CORS Settings
    ALLOWED_ORIGINS: List[str] = Field(
        default=["http://localhost:3000"],
        env="ALLOWED_ORIGINS"
    )
    ALLOWED_HOSTS: List[str] = Field(
        default=["localhost", "127.0.0.1"],
        env="ALLOWED_HOSTS"
    )
    
    # Rate Limiting Settings
    RATE_LIMIT_REDIS_URL: str = Field(
        default="redis://localhost:6379/1",
        env="RATE_LIMIT_REDIS_URL"
    )
    RATE_LIMIT_DEFAULT: str = Field(
        default="1000/hour",
        env="RATE_LIMIT_DEFAULT"
    )
    RATE_LIMIT_REQUESTS: str = Field(
        default="100",
        env="RATE_LIMIT_REQUESTS"
    )
    RATE_LIMIT_WINDOW: str = Field(
        default="60",
        env="RATE_LIMIT_WINDOW"
    )
    
    # Email Settings (for notifications)
    SMTP_HOST: str = Field(
        default="smtp.gmail.com",
        env="SMTP_HOST"
    )
    SMTP_PORT: int = Field(
        default=587,
        env="SMTP_PORT",
        ge=1,
        le=65535
    )
    SMTP_USERNAME: str = Field(
        ...,
        env="SMTP_USERNAME"
    )
    SMTP_PASSWORD: str = Field(
        ...,
        env="SMTP_PASSWORD"
    )
    SMTP_TLS: bool = Field(
        default=True,
        env="SMTP_TLS"
    )
    SMTP_FROM_EMAIL: str = Field(
        default="noreply@iot-platform.com",
        env="SMTP_FROM_EMAIL"
    )
    
    # Alert Engine Settings
    ALERT_ENGINE_URL: str = Field(
        default="http://localhost:3000",
        env="ALERT_ENGINE_URL"
    )
    ALERT_ENGINE_API_KEY: str = Field(
        ...,
        env="ALERT_ENGINE_API_KEY"
    )
    
    # File Upload Settings
    MAX_UPLOAD_SIZE: int = Field(
        default=10485760,  # 10MB
        env="MAX_UPLOAD_SIZE",
        ge=1024,
        le=104857600  # 100MB
    )
    UPLOAD_DIR: str = Field(
        default="/tmp/uploads",
        env="UPLOAD_DIR"
    )
    
    # Monitoring Settings
    PROMETHEUS_ENABLED: bool = Field(
        default=True,
        env="PROMETHEUS_ENABLED"
    )
    SENTRY_DSN: Optional[str] = Field(
        default=None,
        env="SENTRY_DSN"
    )
    
    # Logging Settings
    LOG_LEVEL: str = Field(
        default="INFO",
        env="LOG_LEVEL",
        pattern="^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$"
    )
    LOG_FORMAT: str = Field(
        default="json",
        env="LOG_FORMAT",
        pattern="^(json|text)$"
    )
    
    # Multi-tenant Settings
    MULTI_TENANT_ENABLED: bool = Field(
        default=True,
        env="MULTI_TENANT_ENABLED"
    )
    DEFAULT_ORG_PLAN: str = Field(
        default="starter",
        env="DEFAULT_ORG_PLAN",
        pattern="^(starter|professional|enterprise)$"
    )
    
    # Security Settings
    BCRYPT_ROUNDS: int = Field(
        default=12,
        env="BCRYPT_ROUNDS",
        ge=10,
        le=15
    )
    SESSION_TIMEOUT_MINUTES: int = Field(
        default=30,
        env="SESSION_TIMEOUT_MINUTES",
        ge=5,
        le=1440
    )
    
    @field_validator("ALLOWED_ORIGINS", mode="before")
    def parse_origins(cls, v):
        """Parse comma-separated origins from environment variable."""
        if isinstance(v, str):
            s = v.strip()
            if s.startswith("["):
                try:
                    parsed = json.loads(s)
                    if isinstance(parsed, list):
                        return parsed
                except Exception:
                    pass
            return [origin.strip() for origin in v.split(",")]
        return v
    
    @field_validator("ALLOWED_HOSTS", mode="before")
    def parse_hosts(cls, v):
        """Parse comma-separated hosts from environment variable."""
        if isinstance(v, str):
            s = v.strip()
            if s.startswith("["):
                try:
                    parsed = json.loads(s)
                    if isinstance(parsed, list):
                        return parsed
                except Exception:
                    pass
            return [host.strip() for host in v.split(",")]
        return v
    
    @field_validator("DATABASE_URL", mode="before")
    def validate_database_url(cls, v):
        """Validate database URL format."""
        if not v.startswith(("postgresql://", "postgresql+asyncpg://")):
            raise ValueError("DATABASE_URL must be a PostgreSQL URL")
        return v
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    Uses LRU cache to avoid repeated initialization.
    """
    return Settings()


# Global settings instance
settings = get_settings()


# Environment-specific configurations
def is_development() -> bool:
    """Check if running in development environment."""
    return settings.ENVIRONMENT == "development"


def is_production() -> bool:
    """Check if running in production environment."""
    return settings.ENVIRONMENT == "production"


def is_staging() -> bool:
    """Check if running in staging environment."""
    return settings.ENVIRONMENT == "staging"


# Database URLs for different environments
def get_database_url() -> str:
    """Get database URL based on environment."""
    return settings.DATABASE_URL


def get_redis_url() -> str:
    """Get Redis URL based on environment."""
    return settings.REDIS_URL


# Security configurations
def get_jwt_settings() -> dict:
    """Get JWT configuration settings."""
    return {
        "algorithm": settings.JWT_ALGORITHM,
        "access_token_expire_minutes": settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES,
        "refresh_token_expire_days": settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS,
        "issuer": settings.JWT_ISSUER,
        "audience": settings.JWT_AUDIENCE,
    }


# CORS configuration
def get_cors_config() -> dict:
    """Get CORS configuration settings."""
    return {
        "allow_origins": settings.ALLOWED_ORIGINS,
        "allow_credentials": True,
        "allow_methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["*"],
        "expose_headers": ["X-Total-Count", "X-Rate-Limit-Remaining"],
    }


# Rate limiting configuration
def get_rate_limit_config() -> dict:
    """Get rate limiting configuration."""
    return {
        "redis_url": settings.RATE_LIMIT_REDIS_URL,
        "default_limit": settings.RATE_LIMIT_DEFAULT,
        "limits": {
            "anonymous": "100/hour",
            "authenticated": "1000/hour",
            "premium": "10000/hour",
            "enterprise": "unlimited",
        }
    }


# Email configuration
def get_email_config() -> dict:
    """Get email configuration for notifications."""
    return {
        "host": settings.SMTP_HOST,
        "port": settings.SMTP_PORT,
        "username": settings.SMTP_USERNAME,
        "password": settings.SMTP_PASSWORD,
        "use_tls": settings.SMTP_TLS,
        "from_email": settings.SMTP_FROM_EMAIL,
    }


# InfluxDB configuration
def get_influxdb_config() -> dict:
    """Get InfluxDB configuration."""
    return {
        "url": settings.INFLUXDB_URL,
        "token": settings.INFLUXDB_TOKEN,
        "org": settings.INFLUXDB_ORG,
        "bucket": settings.INFLUXDB_BUCKET,
    }


# MQTT configuration
def get_mqtt_config() -> dict:
    """Get MQTT broker configuration."""
    return {
        "host": settings.MQTT_BROKER_HOST,
        "port": settings.MQTT_BROKER_PORT,
        "username": settings.MQTT_USERNAME,
        "password": settings.MQTT_PASSWORD,
        "tls_enabled": settings.MQTT_TLS_ENABLED,
        "tls_ca_cert": settings.MQTT_TLS_CA_CERT,
    }


# Monitoring configuration
def get_monitoring_config() -> dict:
    """Get monitoring and observability configuration."""
    return {
        "prometheus_enabled": settings.PROMETHEUS_ENABLED,
        "sentry_dsn": settings.SENTRY_DSN,
        "log_level": settings.LOG_LEVEL,
        "log_format": settings.LOG_FORMAT,
    }


# Multi-tenant configuration
def get_tenant_config() -> dict:
    """Get multi-tenant configuration."""
    return {
        "enabled": settings.MULTI_TENANT_ENABLED,
        "default_plan": settings.DEFAULT_ORG_PLAN,
    }


# Export configuration functions for easy import
__all__ = [
    "settings",
    "get_settings",
    "is_development",
    "is_production",
    "is_staging",
    "get_database_url",
    "get_redis_url",
    "get_jwt_settings",
    "get_cors_config",
    "get_rate_limit_config",
    "get_email_config",
    "get_influxdb_config",
    "get_mqtt_config",
    "get_monitoring_config",
    "get_tenant_config",
]
