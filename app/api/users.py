"""
User management API endpoints.

This module contains endpoints for user CRUD operations, including
creating, reading, updating, and deleting users.
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from ..db.database import get_db
from ..services.user_service import UserService, get_user_service
from ..schemas.user import UserResponse, UserUpdate, PasswordChange
from ..auth import get_current_user, get_current_active_user
from ..models.user import User

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
):
    """
    Get current user's profile information.
    
    This endpoint returns the profile information of the currently authenticated user.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Current user's profile information
    """
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_current_user(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    user_service: UserService = Depends(get_user_service)
):
    """
    Update current user's profile information.
    
    This endpoint allows the authenticated user to update their profile information.
    Only the fields provided in the request will be updated.
    
    Args:
        user_data: User update data
        current_user: Current authenticated user
        user_service: User service instance
        
    Returns:
        Updated user information
        
    Raises:
        HTTPException: If email or username conflicts with existing users
    """
    updated_user = user_service.update_user(current_user.id, user_data)
    return updated_user


@router.post("/me/change-password")
async def change_password(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_active_user),
    user_service: UserService = Depends(get_user_service)
):
    """
    Change current user's password.
    
    This endpoint allows the authenticated user to change their password
    by providing their current password and a new password.
    
    Args:
        password_data: Password change data
        current_user: Current authenticated user
        user_service: User service instance
        
    Returns:
        Success message
        
    Raises:
        HTTPException: If current password is incorrect
    """
    user_service.change_password(current_user.id, password_data)
    return {"message": "Password changed successfully"}


@router.get("/", response_model=List[UserResponse])
async def get_users(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    current_user: User = Depends(get_current_active_user),
    user_service: UserService = Depends(get_user_service)
):
    """
    Get a list of users with pagination.
    
    This endpoint returns a paginated list of users. Only authenticated users
    can access this endpoint.
    
    Args:
        skip: Number of records to skip (for pagination)
        limit: Maximum number of records to return
        current_user: Current authenticated user
        user_service: User service instance
        
    Returns:
        List of users
    """
    users = user_service.get_users(skip=skip, limit=limit)
    return users


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    current_user: User = Depends(get_current_active_user),
    user_service: UserService = Depends(get_user_service)
):
    """
    Get a specific user by ID.
    
    This endpoint returns the profile information of a specific user.
    Only authenticated users can access this endpoint.
    
    Args:
        user_id: The user's unique identifier
        current_user: Current authenticated user
        user_service: User service instance
        
    Returns:
        User information
        
    Raises:
        HTTPException: If user is not found
    """
    user = user_service.get_user_by_id(user_id)
    return user


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    user_service: UserService = Depends(get_user_service)
):
    """
    Update a specific user by ID.
    
    This endpoint allows updating a user's information. Only the user themselves
    or an admin can update user information.
    
    Args:
        user_id: The user's unique identifier
        user_data: User update data
        current_user: Current authenticated user
        user_service: User service instance
        
    Returns:
        Updated user information
        
    Raises:
        HTTPException: If user is not found or unauthorized
    """
    # Check if user is updating their own profile
    if current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this user"
        )
    
    updated_user = user_service.update_user(user_id, user_data)
    return updated_user


@router.delete("/{user_id}")
async def delete_user(
    user_id: int,
    current_user: User = Depends(get_current_active_user),
    user_service: UserService = Depends(get_user_service)
):
    """
    Delete a specific user by ID.
    
    This endpoint deletes a user account. Only the user themselves
    or an admin can delete user accounts.
    
    Args:
        user_id: The user's unique identifier
        current_user: Current authenticated user
        user_service: User service instance
        
    Returns:
        Success message
        
    Raises:
        HTTPException: If user is not found or unauthorized
    """
    # Check if user is deleting their own account
    if current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this user"
        )
    
    user_service.delete_user(user_id)
    return {"message": "User deleted successfully"}
