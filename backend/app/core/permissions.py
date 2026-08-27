from enum import Enum
from functools import wraps
from fastapi import HTTPException, status


class UserRole(str, Enum):
    SUPER_ADMIN = "SUPER_ADMIN"
    STATE_ADMIN = "STATE_ADMIN"
    DISTRICT_ADMIN = "DISTRICT_ADMIN"
    TRAINER = "TRAINER"
    EMPLOYER = "EMPLOYER"


ROLE_HIERARCHY = {
    UserRole.SUPER_ADMIN: 5,
    UserRole.STATE_ADMIN: 4,
    UserRole.DISTRICT_ADMIN: 3,
    UserRole.TRAINER: 2,
    UserRole.EMPLOYER: 1,
}


def require_role(*allowed_roles: UserRole):
    """Dependency that checks if the current user has one of the allowed roles."""
    def role_checker(current_user):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return current_user
    return role_checker


def check_role(user_role: UserRole, *allowed_roles: UserRole) -> bool:
    return user_role in allowed_roles


def check_role_hierarchy(user_role: UserRole, required_role: UserRole) -> bool:
    return ROLE_HIERARCHY.get(user_role, 0) >= ROLE_HIERARCHY.get(required_role, 0)
