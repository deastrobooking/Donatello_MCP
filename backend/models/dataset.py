"""
Dataset models for tracking scraped data and versions
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from backend.database.connection import Base
import enum


class DatasetStatus(str, enum.Enum):
    """Dataset workflow status"""
    PENDING = "pending"          # Being created
    REVIEW = "review"            # Awaiting review
    APPROVED = "approved"        # Finalized
    ARCHIVED = "archived"        # Old version


class DatasetType(str, enum.Enum):
    """Type of dataset source"""
    GITHUB = "github"
    ARXIV = "arxiv"
    CUSTOM = "custom"


class Dataset(Base):
    __tablename__ = "datasets"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String, nullable=True, index=True)  # For organizing datasets into folders
    
    # Type and source
    dataset_type = Column(SQLEnum(DatasetType), nullable=False)
    source_info = Column(JSON, nullable=True)  # Original params (repo name, query, etc.)
    
    # Status
    status = Column(SQLEnum(DatasetStatus), default=DatasetStatus.PENDING, nullable=False)
    item_count = Column(Integer, default=0, nullable=False)
    verified_count = Column(Integer, default=0, nullable=False)
    
    # File paths
    parquet_path = Column(String, nullable=True)
    jsonl_path = Column(String, nullable=True)
    
    # Ownership and versioning
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    parent_id = Column(Integer, ForeignKey("datasets.id"), nullable=True)  # For versioning
    version = Column(Integer, default=1, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    approved_at = Column(DateTime, nullable=True)
    approved_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Relationships
    created_by = relationship("User", foreign_keys=[created_by_id])
    approved_by = relationship("User", foreign_keys=[approved_by_id])
    annotations = relationship("Annotation", back_populates="dataset")
    comments = relationship("Comment", back_populates="dataset")


class Annotation(Base):
    """User annotations on dataset items"""
    __tablename__ = "annotations"
    
    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False)
    item_index = Column(Integer, nullable=False)  # Index in dataset
    
    # Annotation data
    tags = Column(JSON, nullable=True)  # List of tags
    quality_vote = Column(Integer, nullable=True)  # 1-5 star rating
    notes = Column(Text, nullable=True)
    
    # Ownership
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    dataset = relationship("Dataset", back_populates="annotations")
    created_by = relationship("User")


class Comment(Base):
    """Discussion threads on datasets"""
    __tablename__ = "comments"
    
    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False)
    parent_id = Column(Integer, ForeignKey("comments.id"), nullable=True)  # For threading
    
    # Comment content
    content = Column(Text, nullable=False)
    item_index = Column(Integer, nullable=True)  # Optional: specific item reference
    
    # Ownership
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    dataset = relationship("Dataset", back_populates="comments")
    created_by = relationship("User")
    replies = relationship("Comment")
