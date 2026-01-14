"""
Authentication module containing JWT handlers and dependencies.
"""

from .jwt_handler import (
    get_current_user,
    get_current_active_user,
    get_current_verified_user,
    get_optional_current_user
)

__all__ = [
    "get_current_user",
    "get_current_active_user", 
    "get_current_verified_user",
    "get_optional_current_user"
]
