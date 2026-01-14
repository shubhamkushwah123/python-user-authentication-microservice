"""
JWT authentication handler.

This module provides JWT token creation, verification, and user authentication
dependencies for FastAPI endpoints.
"""

from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from ..services.user_service import UserService, get_user_service
from ..schemas.user import TokenData
from ..core.security import verify_token

# HTTP Bearer token scheme.
# auto_error=False is important for optional-auth endpoints.
security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    user_service: UserService = Depends(get_user_service)
):
    """
    Dependency to get the current authenticated user.
    
    Args:
        credentials: HTTP Bearer credentials from the request
        db: Database session
        user_service: User service instance
        
    Returns:
        Current authenticated User object
        
    Raises:
        HTTPException: If token is invalid or user not found
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Verify and decode the JWT token
        payload = verify_token(credentials.credentials)
        username: str = payload.get("sub")
        user_id: int = payload.get("user_id")
        
        if username is None or user_id is None:
            raise credentials_exception
            
        token_data = TokenData(username=username, user_id=user_id)
    except Exception:
        raise credentials_exception
    
    # Get user from database
    user = user_service.get_user_by_id(token_data.user_id)
    if user is None:
        raise credentials_exception
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    return user


async def get_current_active_user(
    current_user = Depends(get_current_user)
):
    """
    Dependency to get the current active user.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Current active User object
        
    Raises:
        HTTPException: If user is not active
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return current_user


async def get_current_verified_user(
    current_user = Depends(get_current_active_user)
):
    """
    Dependency to get the current verified user.
    
    Args:
        current_user: Current active user
        
    Returns:
        Current verified User object
        
    Raises:
        HTTPException: If user is not verified
    """
    if not current_user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email not verified"
        )
    return current_user


async def get_optional_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    user_service: UserService = Depends(get_user_service)
):
    """
    Dependency to get the current user if authenticated, otherwise None.
    
    This is useful for endpoints that work with or without authentication.
    
    Args:
        credentials: HTTP Bearer credentials from the request (optional)
        db: Database session
        user_service: User service instance
        
    Returns:
        Current authenticated User object or None
    """
    if credentials is None:
        return None

    try:
        return await get_current_user(credentials, user_service)
    except HTTPException:
        return None
