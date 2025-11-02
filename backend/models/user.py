"""
User model for authentication and permissions
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum as SQLEnum
from backend.database.connection import Base
import enum
from sqlalchemy.orm import relationship


class UserRole(str, enum.Enum):
    """User roles for RBAC"""
    COLLECTOR = "collector"  # Can start scraping jobs
    REVIEWER = "reviewer"    # Can annotate and comment
    APPROVER = "approver"    # Can finalize datasets
    ADMIN = "admin"          # Full access


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)

    # Role and permissions
    role = Column(SQLEnum(UserRole), default=UserRole.COLLECTOR, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    last_login = Column(DateTime, nullable=True)

    # Relationships
    datasets = relationship("Dataset", back_populates="created_by")
    jobs = relationship("Job", back_populates="created_by")
    comments = relationship("Comment", back_populates="created_by")
    searches = relationship("SearchHistory", back_populates="user")

    def has_permission(self, required_role: UserRole) -> bool:
        """Check if user has required role or higher"""
        role_hierarchy = {
            UserRole.COLLECTOR: 1,
            UserRole.REVIEWER: 2,
            UserRole.APPROVER: 3,
            UserRole.ADMIN: 4
        }
        return role_hierarchy.get(self.role, 0) >= role_hierarchy.get(required_role, 0)