"""
Arxiv papers API endpoints
"""
from fastapi import APIRouter, Query, HTTPException
from typing import Optional
from src.services.arxiv_service import ArxivService

router = APIRouter(prefix="/arxiv", tags=["arxiv"])

# Initialize service
arxiv_service = ArxivService()


@router.get("/search")
async def search_papers(
    search_query: Optional[str] = Query(None, description="General search query"),
    title: Optional[str] = Query(None, description="Search in titles"),
    author: Optional[str] = Query(None, description="Search by author"),
    abstract: Optional[str] = Query(None, description="Search in abstracts"),
    category: Optional[str] = Query(None, description="Filter by category (e.g., cs.AI)"),
    max_results: int = Query(10, ge=1, le=100, description="Maximum results"),
    sort_by: str = Query("relevance", description="Sort by: relevance, lastUpdatedDate, submittedDate")
):
    """
    Advanced Arxiv search with field-specific queries.
    Follows Arxiv API best practices with automatic rate limiting.
    """
    try:
        result = await arxiv_service.search(
            search_query=search_query,
            title=title,
            author=author,
            abstract=abstract,
            category=category,
            max_results=max_results,
            sort_by=sort_by
        )
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/recent")
async def get_recent_papers(
    category: Optional[str] = Query(None, description="Arxiv category (e.g., cs.AI, math.CO)"),
    days_back: int = Query(7, ge=1, le=30, description="Days to look back"),
    max_results: int = Query(20, ge=1, le=100, description="Maximum results")
):
    """
    Get recently submitted papers from Arxiv.
    """
    try:
        papers = await arxiv_service.search_recent(
            category=category,
            days_back=days_back,
            max_results=max_results
        )
        
        return {
            "category": category or "all",
            "days_back": days_back,
            "count": len(papers),
            "papers": papers
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/paper/{arxiv_id}")
async def get_paper(arxiv_id: str):
    """
    Get a specific paper by Arxiv ID.
    """
    try:
        paper = await arxiv_service.get_paper_by_id(arxiv_id)
        
        if not paper:
            raise HTTPException(status_code=404, detail="Paper not found")
        
        return paper
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
