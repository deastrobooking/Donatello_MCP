"""
Dataset management API endpoints
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from backend.database.connection import get_db
from backend.models.user import User
from backend.models.dataset import Dataset, DatasetStatus, Annotation, Comment
from backend.schemas.dataset import (
    DatasetCreate, DatasetUpdate, DatasetResponse,
    AnnotationCreate, AnnotationResponse,
    CommentCreate, CommentResponse
)
from backend.auth.security import get_current_active_user
from backend.auth.permissions import require_collector, require_reviewer, require_approver, require_admin

router = APIRouter(prefix="/datasets", tags=["datasets"])


@router.get("/", response_model=List[DatasetResponse])
async def list_datasets(
    status: Optional[DatasetStatus] = None,
    category: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List all datasets with optional filtering"""
    query = db.query(Dataset)
    
    if status:
        query = query.filter(Dataset.status == status)
    
    if category:
        query = query.filter(Dataset.category == category)
    
    datasets = query.offset(skip).limit(limit).all()
    return datasets


@router.get("/{dataset_id}", response_model=DatasetResponse)
async def get_dataset(
    dataset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific dataset by ID"""
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found"
        )
    return dataset


@router.post("/", response_model=DatasetResponse, status_code=status.HTTP_201_CREATED)
async def create_dataset(
    dataset_data: DatasetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_collector)
):
    """Create a new dataset"""
    from backend.models.job import Job, JobType, JobStatus
    from datetime import datetime
    
    new_dataset = Dataset(
        name=dataset_data.name,
        description=dataset_data.description,
        category=dataset_data.category,
        dataset_type=dataset_data.dataset_type,
        source_info=dataset_data.source_info,
        created_by_id=current_user.id
    )
    
    db.add(new_dataset)
    db.commit()
    db.refresh(new_dataset)
    
    # Create a job for this dataset
    job_type_map = {
        "github": JobType.SCRAPE_GITHUB,
        "arxiv": JobType.SCRAPE_ARXIV,
        "custom": JobType.PROCESS_FILES
    }
    
    new_job = Job(
        job_type=job_type_map.get(dataset_data.dataset_type, JobType.PROCESS_FILES),
        status=JobStatus.QUEUED,
        params=dataset_data.source_info or {},
        progress=0,
        current_step="Initializing...",
        created_by_id=current_user.id,
        dataset_id=new_dataset.id
    )
    
    db.add(new_job)
    db.commit()
    
    # TODO: Queue actual processing job in background worker
    # For now, simulate completion
    new_job.status = JobStatus.RUNNING
    new_job.started_at = datetime.utcnow()
    new_job.progress = 50
    new_job.current_step = "Processing data..."
    db.commit()
    
    return new_dataset


@router.patch("/{dataset_id}", response_model=DatasetResponse)
async def update_dataset(
    dataset_id: int,
    dataset_data: DatasetUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_approver)
):
    """Update a dataset"""
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found"
        )
    
    # Update fields
    for field, value in dataset_data.model_dump(exclude_unset=True).items():
        setattr(dataset, field, value)
    
    db.commit()
    db.refresh(dataset)
    
    return dataset


@router.delete("/{dataset_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_dataset(
    dataset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete a dataset"""
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found"
        )
    
    db.delete(dataset)
    db.commit()


@router.post("/{dataset_id}/annotations", response_model=AnnotationResponse, status_code=status.HTTP_201_CREATED)
async def create_annotation(
    dataset_id: int,
    annotation_data: AnnotationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_reviewer)
):
    """Add an annotation to a dataset item"""
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found"
        )
    
    annotation = Annotation(
        dataset_id=dataset_id,
        item_index=annotation_data.item_index,
        tags=annotation_data.tags,
        quality_vote=annotation_data.quality_vote,
        notes=annotation_data.notes,
        created_by_id=current_user.id
    )
    
    db.add(annotation)
    db.commit()
    db.refresh(annotation)
    
    return annotation


@router.post("/{dataset_id}/comments", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
async def create_comment(
    dataset_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Add a comment to a dataset"""
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found"
        )
    
    comment = Comment(
        dataset_id=dataset_id,
        content=comment_data.content,
        item_index=comment_data.item_index,
        parent_id=comment_data.parent_id,
        created_by_id=current_user.id
    )
    
    db.add(comment)
    db.commit()
    db.refresh(comment)
    
    return comment


@router.get("/{dataset_id}/comments", response_model=List[CommentResponse])
async def get_comments(
    dataset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all comments for a dataset"""
    comments = db.query(Comment).filter(Comment.dataset_id == dataset_id).all()
    return comments
