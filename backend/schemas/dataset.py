"""
Pydantic schemas for dataset-related requests and responses
"""
from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel
from backend.models.dataset import DatasetStatus, DatasetType


class DatasetCreate(BaseModel):
    name: str
    description: Optional[str] = None
    category: Optional[str] = None
    dataset_type: DatasetType
    source_info: Optional[Dict[str, Any]] = None


class DatasetUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    status: Optional[DatasetStatus] = None


class DatasetResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    category: Optional[str] = None
    dataset_type: DatasetType
    status: DatasetStatus
    item_count: int
    verified_count: int
    version: int
    created_at: datetime
    updated_at: datetime
    parquet_path: Optional[str] = None
    jsonl_path: Optional[str] = None
    
    class Config:
        from_attributes = True


class AnnotationCreate(BaseModel):
    item_index: int
    tags: Optional[List[str]] = None
    quality_vote: Optional[int] = None
    notes: Optional[str] = None


class AnnotationResponse(BaseModel):
    id: int
    dataset_id: int
    item_index: int
    tags: Optional[List[str]] = None
    quality_vote: Optional[int] = None
    notes: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class CommentCreate(BaseModel):
    content: str
    item_index: Optional[int] = None
    parent_id: Optional[int] = None


class CommentResponse(BaseModel):
    id: int
    dataset_id: int
    content: str
    item_index: Optional[int] = None
    parent_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
