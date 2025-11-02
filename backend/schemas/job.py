"""
Pydantic schemas for job-related requests and responses
"""
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel
from backend.models.job import JobStatus, JobType


class JobCreate(BaseModel):
    job_type: JobType
    params: Dict[str, Any]


class JobResponse(BaseModel):
    id: int
    job_type: JobType
    status: JobStatus
    progress: int
    current_step: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    
    class Config:
        from_attributes = True


class JobUpdate(BaseModel):
    status: Optional[JobStatus] = None
    progress: Optional[int] = None
    current_step: Optional[str] = None
    error_message: Optional[str] = None
    result: Optional[Dict[str, Any]] = None
