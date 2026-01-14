"""
Configuration management for the user microservice.

This module handles all application configuration using Pydantic Settings
for type-safe configuration management with environment variable support.
"""

from typing import Optional, Union
from pydantic import EmailStr, Field, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings with environment variable support.
    
    All configuration is loaded from environment variables with sensible defaults.
    """
    
    # Application settings
    app_name: str = Field(default="User Microservice", description="Application name")
    app_version: str = Field(default="1.0.0", description="Application version")
    debug: bool = Field(default=False, description="Enable debug mode")
    
    # Server settings
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, description="Server port")
    
    # Database settings
    database_url: str = Field(
        default="postgresql://user:password@localhost/userdb",
        description="Database connection URL"
    )
    
    # Security settings
    secret_key: str = Field(
        default="your-secret-key-change-in-production",
        description="JWT secret key - CHANGE IN PRODUCTION"
    )
    algorithm: str = Field(default="HS256", description="JWT algorithm")
    access_token_expire_minutes: int = Field(
        default=30,
        description="Access token expiration time in minutes"
    )
    
    # CORS settings
    allowed_origins: str = Field(
        default="http://localhost:3000,http://localhost:8080",
        description="Allowed CORS origins (comma-separated)"
    )
    
    # Logging settings
    log_level: str = Field(default="INFO", description="Logging level")
    
    class Config:
        env_file = ".env.local"
        case_sensitive = False


# Global settings instance
settings = Settings()
