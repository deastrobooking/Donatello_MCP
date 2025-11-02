"""
Vector search and LLM compliance API endpoints
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import text
from pydantic import BaseModel

from backend.database.connection import get_db
from backend.models.user import User
from backend.models.dataset import Dataset
from backend.models.vector_store import DatasetEmbedding, ComplianceCheck
from backend.services.llm_service import llm_service
from backend.auth.permissions import require_collector, require_reviewer

router = APIRouter(prefix="/vector", tags=["vector-search"])


# Schemas
class EmbeddingCreate(BaseModel):
    dataset_id: int
    item_index: int
    content: str
    content_type: str = "text"


class SimilaritySearchQuery(BaseModel):
    query: str
    dataset_id: Optional[int] = None
    content_type: Optional[str] = None
    top_k: int = 5


class SimilarityResult(BaseModel):
    id: int
    dataset_id: int
    item_index: int
    content: str
    similarity: float
    
    class Config:
        from_attributes = True


class ComplianceCheckRequest(BaseModel):
    dataset_id: int
    item_index: int
    content: str
    check_type: str = "quality"
    criteria: dict = {
        "min_length": 50,
        "requires_documentation": True
    }


class ComplianceCheckResponse(BaseModel):
    id: int
    is_compliant: bool
    compliance_score: float
    issues_found: Optional[List[str]]
    recommendations: Optional[List[str]]
    
    class Config:
        from_attributes = True


@router.post("/embeddings/", status_code=status.HTTP_201_CREATED)
async def create_embedding(
    embed_data: EmbeddingCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_collector)
):
    """Generate and store vector embedding for dataset item"""
    if not llm_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="LLM service not configured. Please set LLM_API_KEY environment variable."
        )
    
    # Check if dataset exists
    dataset = db.query(Dataset).filter(Dataset.id == embed_data.dataset_id).first()
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found"
        )
    
    # Generate embedding
    try:
        embedding = await llm_service.generate_embedding(embed_data.content)
        tokens = llm_service.count_tokens(embed_data.content)
        
        # Store embedding
        db_embedding = DatasetEmbedding(
            dataset_id=embed_data.dataset_id,
            item_index=embed_data.item_index,
            content=embed_data.content,
            content_type=embed_data.content_type,
            embedding=embedding,
            tokens=tokens
        )
        db.add(db_embedding)
        db.commit()
        db.refresh(db_embedding)
        
        return {
            "id": db_embedding.id,
            "dataset_id": db_embedding.dataset_id,
            "item_index": db_embedding.item_index,
            "tokens": tokens,
            "message": "Embedding created successfully"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate embedding: {str(e)}"
        )


@router.post("/search/", response_model=List[SimilarityResult])
async def semantic_search(
    query: SimilaritySearchQuery,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_collector)
):
    """Semantic similarity search using vector embeddings"""
    if not llm_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="LLM service not configured"
        )
    
    try:
        # Generate query embedding
        query_embedding = await llm_service.generate_embedding(query.query)
        
        # Build SQL query with optional filters
        sql = """
            SELECT 
                id, dataset_id, item_index, content,
                1 - (embedding <=> :embedding) AS similarity
            FROM dataset_embeddings
            WHERE 1=1
        """
        params = {"embedding": str(query_embedding), "top_k": query.top_k}
        
        if query.dataset_id:
            sql += " AND dataset_id = :dataset_id"
            params["dataset_id"] = query.dataset_id
        
        if query.content_type:
            sql += " AND content_type = :content_type"
            params["content_type"] = query.content_type
        
        sql += " ORDER BY embedding <=> :embedding LIMIT :top_k"
        
        # Execute search
        results = db.execute(text(sql), params).fetchall()
        
        return [
            SimilarityResult(
                id=r.id,
                dataset_id=r.dataset_id,
                item_index=r.item_index,
                content=r.content[:500],  # Truncate for response
                similarity=float(r.similarity)
            )
            for r in results
        ]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {str(e)}"
        )


@router.post("/compliance/check/", response_model=ComplianceCheckResponse)
async def check_compliance(
    check_request: ComplianceCheckRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_reviewer)
):
    """Run LLM-powered compliance check on dataset item"""
    if not llm_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="LLM service not configured"
        )
    
    # Check if dataset exists
    dataset = db.query(Dataset).filter(Dataset.id == check_request.dataset_id).first()
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found"
        )
    
    try:
        # Find similar compliant items for context
        query_embedding = await llm_service.generate_embedding(check_request.content)
        similar_sql = text("""
            SELECT content FROM dataset_embeddings
            WHERE dataset_id = :dataset_id
            ORDER BY embedding <=> :embedding
            LIMIT 3
        """)
        similar = db.execute(
            similar_sql,
            {"dataset_id": check_request.dataset_id, "embedding": str(query_embedding)}
        ).fetchall()
        
        context = [{"content": r.content} for r in similar]
        
        # Run compliance check
        result = await llm_service.check_compliance(
            content=check_request.content,
            check_type=check_request.check_type,
            criteria=check_request.criteria,
            context=context
        )
        
        # Store compliance check result
        db_check = ComplianceCheck(
            dataset_id=check_request.dataset_id,
            item_index=check_request.item_index,
            is_compliant=result["is_compliant"],
            compliance_score=result["score"],
            issues_found=result.get("issues"),
            recommendations=result.get("recommendations"),
            model_used=llm_service.chat_model,
            prompt_tokens=result["tokens"]["prompt"],
            completion_tokens=result["tokens"]["completion"],
            check_type=check_request.check_type,
            criteria=check_request.criteria,
            checked_by_id=current_user.id,
            auto_checked=False
        )
        db.add(db_check)
        db.commit()
        db.refresh(db_check)
        
        return db_check
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Compliance check failed: {str(e)}"
        )


@router.get("/compliance/{dataset_id}/history/", response_model=List[ComplianceCheckResponse])
async def get_compliance_history(
    dataset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_collector)
):
    """Get compliance check history for a dataset"""
    checks = db.query(ComplianceCheck).filter(
        ComplianceCheck.dataset_id == dataset_id
    ).order_by(ComplianceCheck.created_at.desc()).limit(50).all()
    
    return checks
