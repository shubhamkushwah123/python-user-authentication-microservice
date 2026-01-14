"""
Pydantic schemas for user operations.

This module defines the request and response schemas for user-related API endpoints,
providing data validation and serialization.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, validator


class UserBase(BaseModel):
    """
    Base user schema with common fields.
    
    This schema contains fields that are shared across multiple user operations.
    """
    email: EmailStr = Field(..., description="User's email address")
    username: str = Field(..., min_length=3, max_length=50, description="User's username")
    first_name: Optional[str] = Field(None, max_length=100, description="User's first name")
    last_name: Optional[str] = Field(None, max_length=100, description="User's last name")
    bio: Optional[str] = Field(None, max_length=500, description="User's biography")
    
    @validator('username')
    def validate_username(cls, v):
        """Validate username format."""
        if not v.isalnum() and '_' not in v:
            raise ValueError('Username must be alphanumeric and can contain underscores')
        return v


class UserCreate(UserBase):
    """
    Schema for creating a new user.
    
    Includes password field which is required for user creation.
    """
    password: str = Field(..., min_length=8, max_length=100, description="User's password")
    
    @validator('password')
    def validate_password(cls, v):
        """Validate password strength."""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v


class UserUpdate(BaseModel):
    """
    Schema for updating an existing user.
    
    All fields are optional to allow partial updates.
    """
    email: Optional[EmailStr] = Field(None, description="User's email address")
    username: Optional[str] = Field(None, min_length=3, max_length=50, description="User's username")
    first_name: Optional[str] = Field(None, max_length=100, description="User's first name")
    last_name: Optional[str] = Field(None, max_length=100, description="User's last name")
    bio: Optional[str] = Field(None, max_length=500, description="User's biography")
    is_active: Optional[bool] = Field(None, description="User's active status")
    
    @validator('username')
    def validate_username(cls, v):
        """Validate username format."""
        if v is not None and not v.isalnum() and '_' not in v:
            raise ValueError('Username must be alphanumeric and can contain underscores')
        return v


class UserResponse(UserBase):
    """
    Schema for user response data.
    
    Excludes sensitive information like passwords.
    """
    id: int = Field(..., description="User's unique identifier")
    is_active: bool = Field(..., description="User's active status")
    is_verified: bool = Field(..., description="User's verification status")
    created_at: datetime = Field(..., description="Timestamp when user was created")
    updated_at: datetime = Field(..., description="Timestamp when user was last updated")
    last_login: Optional[datetime] = Field(None, description="Timestamp of user's last login")
    
    class Config:
        """Pydantic configuration."""
        from_attributes = True


class UserLogin(BaseModel):
    """
    Schema for user login request.
    """
    username_or_email: str = Field(..., description="Username or email address")
    password: str = Field(..., description="User's password")


class Token(BaseModel):
    """
    Schema for JWT token response.
    """
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Token expiration time in seconds")


class TokenData(BaseModel):
    """
    Schema for token data extraction.
    """
    username: Optional[str] = None
    user_id: Optional[int] = None


class PasswordChange(BaseModel):
    """
    Schema for password change request.
    """
    current_password: str = Field(..., description="Current password")
    new_password: str = Field(..., min_length=8, max_length=100, description="New password")
    
    @validator('new_password')
    def validate_new_password(cls, v):
        """Validate new password strength."""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v
