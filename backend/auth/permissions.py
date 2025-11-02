"""
Role-based access control guards
"""
from fastapi import Depends, HTTPException, status
from backend.models.user import User, UserRole
from backend.auth.security import get_current_active_user


def require_role(required_role: UserRole):
    """Dependency factory for role-based access control"""
    async def role_checker(current_user: User = Depends(get_current_active_user)) -> User:
        if not current_user.has_permission(required_role):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. {required_role.value} role or higher required."
            )
        return current_user
    return role_checker


# Convenience dependencies for common roles
async def require_collector(current_user: User = Depends(get_current_active_user)) -> User:
    """Require Collector role or higher"""
    if not current_user.has_permission(UserRole.COLLECTOR):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Collector role or higher required"
        )
    return current_user


async def require_reviewer(current_user: User = Depends(get_current_active_user)) -> User:
    """Require Reviewer role or higher"""
    if not current_user.has_permission(UserRole.REVIEWER):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Reviewer role or higher required"
        )
    return current_user


async def require_approver(current_user: User = Depends(get_current_active_user)) -> User:
    """Require Approver role or higher"""
    if not current_user.has_permission(UserRole.APPROVER):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Approver role or higher required"
        )
    return current_user


async def require_admin(current_user: User = Depends(get_current_active_user)) -> User:
    """Require Admin role"""
    if not current_user.has_permission(UserRole.ADMIN):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin role required"
        )
    return current_user
