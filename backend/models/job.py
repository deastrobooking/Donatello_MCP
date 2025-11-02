"""
Background job tracking for scraping tasks
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from backend.database.connection import Base
import enum


class JobStatus(str, enum.Enum):
    """Job execution status"""
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class JobType(str, enum.Enum):
    """Type of scraping job"""
    GITHUB_SCRAPE = "github_scrape"
    ARXIV_SCRAPE = "arxiv_scrape"
    CUSTOM_PROCESS = "custom_process"


class Job(Base):
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    job_type = Column(SQLEnum(JobType), nullable=False)
    status = Column(SQLEnum(JobStatus), default=JobStatus.QUEUED, nullable=False)
    
    # Job configuration
    params = Column(JSON, nullable=False)  # Input parameters
    result = Column(JSON, nullable=True)   # Output data
    
    # Progress tracking
    progress = Column(Integer, default=0, nullable=False)  # 0-100
    current_step = Column(String, nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Relationships
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    created_by = relationship("User")
    dataset = relationship("Dataset")
