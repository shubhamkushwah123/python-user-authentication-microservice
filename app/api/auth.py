"""
Authentication API endpoints.

This module contains endpoints for user authentication, including login,
registration, and token management.
"""

from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..db.database import get_db
from ..services.user_service import UserService, get_user_service
from ..schemas.user import UserCreate, UserLogin, UserResponse, Token
from ..core.security import create_access_token
from ..core.config import settings

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    user_service: UserService = Depends(get_user_service)
):
    """
    Register a new user.
    
    This endpoint creates a new user account with the provided credentials.
    The password is automatically hashed before storage.
    
    Args:
        user_data: User registration data
        db: Database session
        user_service: User service instance
        
    Returns:
        Created user information (excluding password)
        
    Raises:
        HTTPException: If email or username already exists
    """
    user = user_service.create_user(user_data)
    return user


@router.post("/login", response_model=Token)
async def login(
    login_data: UserLogin,
    db: Session = Depends(get_db),
    user_service: UserService = Depends(get_user_service)
):
    """
    Authenticate user and return JWT token.
    
    This endpoint authenticates a user with their email/username and password,
    and returns a JWT access token if authentication is successful.
    
    Args:
        login_data: Login credentials
        db: Database session
        user_service: User service instance
        
    Returns:
        JWT access token
        
    Raises:
        HTTPException: If authentication fails
    """
    # Authenticate user
    user = user_service.authenticate_user(
        login_data.username_or_email, 
        login_data.password
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email/username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account is deactivated"
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": user.username, "user_id": user.id},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": settings.access_token_expire_minutes * 60
    }
