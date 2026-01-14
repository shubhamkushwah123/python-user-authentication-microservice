"""
User model for the database.

This module defines the User SQLAlchemy model with all necessary fields
and relationships for user management.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.sql import func

from ..db.database import Base


class User(Base):
    """
    User model representing user accounts in the system.
    
    This model includes user authentication data, profile information,
    and audit fields for tracking creation and updates.
    """
    
    __tablename__ = "users"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, comment="Unique user identifier")
    
    # Authentication fields
    email = Column(
        String(255), 
        unique=True, 
        index=True, 
        nullable=False,
        comment="User's unique email address"
    )
    username = Column(
        String(50), 
        unique=True, 
        index=True, 
        nullable=False,
        comment="User's unique username"
    )
    hashed_password = Column(
        String(255), 
        nullable=False,
        comment="Hashed password using bcrypt"
    )
    
    # Profile fields
    first_name = Column(
        String(100), 
        nullable=True,
        comment="User's first name"
    )
    last_name = Column(
        String(100), 
        nullable=True,
        comment="User's last name"
    )
    bio = Column(
        Text, 
        nullable=True,
        comment="User's biography or description"
    )
    
    # Status fields
    is_active = Column(
        Boolean, 
        default=True, 
        nullable=False,
        comment="Whether the user account is active"
    )
    is_verified = Column(
        Boolean, 
        default=False, 
        nullable=False,
        comment="Whether the user's email is verified"
    )
    
    # Audit fields
    created_at = Column(
        DateTime(timezone=True), 
        server_default=func.now(),
        comment="Timestamp when user was created"
    )
    updated_at = Column(
        DateTime(timezone=True), 
        server_default=func.now(),
        onupdate=func.now(),
        comment="Timestamp when user was last updated"
    )
    last_login = Column(
        DateTime(timezone=True), 
        nullable=True,
        comment="Timestamp of user's last login"
    )
    
    def __repr__(self):
        """String representation of the User model."""
        return f"<User(id={self.id}, email={self.email}, username={self.username})>"
    
    @property
    def full_name(self) -> str:
        """
        Get the user's full name.
        
        Returns:
            Combined first and last name, or username if neither is set
        """
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        elif self.first_name:
            return self.first_name
        else:
            return self.username
