"""
User service layer for business logic and CRUD operations.

This module contains the core business logic for user management,
including CRUD operations, authentication, and data validation.
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import or_
from fastapi import Depends, HTTPException, status

from ..models.user import User
from ..schemas.user import UserCreate, UserUpdate, PasswordChange
from ..core.security import get_password_hash, verify_password
from ..db.database import get_db


class UserService:
    """
    Service class for user-related operations.
    
    This class encapsulates all business logic for user management,
    providing a clean interface between the API layer and the database.
    """
    
    def __init__(self, db: Session):
        """
        Initialize the user service with database session.
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """
        Get a user by their ID.
        
        Args:
            user_id: The user's unique identifier
            
        Returns:
            User object if found, None otherwise
            
        Raises:
            HTTPException: If user is not found
        """
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        return user
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """
        Get a user by their email address.
        
        Args:
            email: The user's email address
            
        Returns:
            User object if found, None otherwise
        """
        return self.db.query(User).filter(User.email == email).first()
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """
        Get a user by their username.
        
        Args:
            username: The user's username
            
        Returns:
            User object if found, None otherwise
        """
        return self.db.query(User).filter(User.username == username).first()
    
    def get_user_by_email_or_username(self, identifier: str) -> Optional[User]:
        """
        Get a user by email or username.
        
        Args:
            identifier: Email address or username
            
        Returns:
            User object if found, None otherwise
        """
        return self.db.query(User).filter(
            or_(User.email == identifier, User.username == identifier)
        ).first()
    
    def get_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """
        Get a list of users with pagination.
        
        Args:
            skip: Number of records to skip (for pagination)
            limit: Maximum number of records to return
            
        Returns:
            List of User objects
        """
        return self.db.query(User).offset(skip).limit(limit).all()
    
    def create_user(self, user_data: UserCreate) -> User:
        """
        Create a new user.
        
        Args:
            user_data: User creation data
            
        Returns:
            Created User object
            
        Raises:
            HTTPException: If email or username already exists
        """
        # Check if user with email already exists
        existing_user = self.get_user_by_email(user_data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Check if username already exists
        existing_username = self.get_user_by_username(user_data.username)
        if existing_username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )
        
        # Create new user
        hashed_password = get_password_hash(user_data.password)
        db_user = User(
            email=user_data.email,
            username=user_data.username,
            hashed_password=hashed_password,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            bio=user_data.bio,
        )
        
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        
        return db_user
    
    def update_user(self, user_id: int, user_data: UserUpdate) -> User:
        """
        Update an existing user.
        
        Args:
            user_id: The user's unique identifier
            user_data: User update data
            
        Returns:
            Updated User object
            
        Raises:
            HTTPException: If user is not found or email/username conflicts
        """
        db_user = self.get_user_by_id(user_id)
        
        # Check email uniqueness if email is being updated
        if user_data.email and user_data.email != db_user.email:
            existing_user = self.get_user_by_email(user_data.email)
            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered"
                )
        
        # Check username uniqueness if username is being updated
        if user_data.username and user_data.username != db_user.username:
            existing_username = self.get_user_by_username(user_data.username)
            if existing_username:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Username already taken"
                )
        
        # Update user fields
        update_data = user_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_user, field, value)
        
        self.db.commit()
        self.db.refresh(db_user)
        
        return db_user
    
    def delete_user(self, user_id: int) -> bool:
        """
        Delete a user.
        
        Args:
            user_id: The user's unique identifier
            
        Returns:
            True if user was deleted successfully
            
        Raises:
            HTTPException: If user is not found
        """
        db_user = self.get_user_by_id(user_id)
        
        self.db.delete(db_user)
        self.db.commit()
        
        return True
    
    def authenticate_user(self, identifier: str, password: str) -> Optional[User]:
        """
        Authenticate a user with email/username and password.
        
        Args:
            identifier: Email address or username
            password: Plain text password
            
        Returns:
            User object if authentication successful, None otherwise
        """
        user = self.get_user_by_email_or_username(identifier)
        if not user:
            return None
        
        if not verify_password(password, user.hashed_password):
            return None
        
        # Update last login timestamp
        user.last_login = datetime.utcnow()
        self.db.commit()
        
        return user
    
    def change_password(self, user_id: int, password_data: PasswordChange) -> bool:
        """
        Change a user's password.
        
        Args:
            user_id: The user's unique identifier
            password_data: Password change data
            
        Returns:
            True if password was changed successfully
            
        Raises:
            HTTPException: If current password is incorrect
        """
        db_user = self.get_user_by_id(user_id)
        
        # Verify current password
        if not verify_password(password_data.current_password, db_user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect"
            )
        
        # Update password
        db_user.hashed_password = get_password_hash(password_data.new_password)
        self.db.commit()
        
        return True
    
    def activate_user(self, user_id: int) -> User:
        """
        Activate a user account.
        
        Args:
            user_id: The user's unique identifier
            
        Returns:
            Updated User object
        """
        db_user = self.get_user_by_id(user_id)
        db_user.is_active = True
        self.db.commit()
        self.db.refresh(db_user)
        return db_user
    
    def deactivate_user(self, user_id: int) -> User:
        """
        Deactivate a user account.
        
        Args:
            user_id: The user's unique identifier
            
        Returns:
            Updated User object
        """
        db_user = self.get_user_by_id(user_id)
        db_user.is_active = False
        self.db.commit()
        self.db.refresh(db_user)
        return db_user


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    """
    Dependency function to get user service instance.
    
    Args:
        db: Database session
        
    Returns:
        UserService instance
    """
    return UserService(db)
