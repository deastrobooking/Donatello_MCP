"""
FastAPI web application for Donatello MCP
Provides REST API and WebSocket endpoints for the frontend
"""
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from backend.config import settings
from backend.database.connection import init_db, get_db
from backend.api import auth, datasets, jobs, vector_search, github_repos, arxiv_papers, synthetic
from backend.websocket.routes import router as websocket_router
from src.tier1.web_search import WebSearchService
from src.tier1.filesystem import FilesystemService
from src.tier1.code_exec import CodeExecutionService
from pydantic import BaseModel
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from backend.models.user import User
from backend.auth.security import get_current_user

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="Collaborative dataset scraper with real-time collaboration",
    version=settings.API_VERSION
)

# Initialize Tier 1 services
web_search_service = WebSearchService()
filesystem_service = FilesystemService()
code_exec_service = CodeExecutionService()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Tier 1 API Schemas
class SearchWebRequest(BaseModel):
    query: str
    max_results: int = 5

class NavigateToRequest(BaseModel):
    url: str

class ReadFileRequest(BaseModel):
    path: str

class WriteFileRequest(BaseModel):
    path: str
    content: str

class ListDirectoryRequest(BaseModel):
    path: str = "."
    recursive: bool = False

class SearchFilesRequest(BaseModel):
    query: str
    path: str = "."
    file_pattern: str = "*"

class ExecuteCodeRequest(BaseModel):
    language: str
    code: str

# Tool request models for the new endpoints
class SearchRequest(BaseModel):
    query: str

class NavigateRequest(BaseModel):
    url: str

class FileReadRequest(BaseModel):
    path: str

class FileWriteRequest(BaseModel):
    path: str
    content: str

# Tier 1 API Endpoints (Existing)
@app.post("/tools/search_web")
async def search_web_tool(request: SearchWebRequest):
    """Search the web using DuckDuckGo"""
    result = await web_search_service.search_web(request.query, request.max_results)
    return {"results": result}

@app.post("/tools/navigate_to")
async def navigate_to_tool(request: NavigateToRequest):
    """Fetch and parse content from a URL"""
    result = await web_search_service.navigate_to(request.url)
    return result

@app.post("/tools/read_file")
async def read_file_tool(request: ReadFileRequest):
    """Read a file from the workspace"""
    result = filesystem_service.read_file(request.path)
    return result

@app.post("/tools/write_file")
async def write_file_tool(request: WriteFileRequest):
    """Write content to a file in the workspace"""
    result = filesystem_service.write_file(request.path, request.content)
    return result

@app.post("/tools/list_directory")
async def list_directory_tool(request: ListDirectoryRequest):
    """List files and directories"""
    result = filesystem_service.list_directory(request.path, request.recursive)
    return result

@app.post("/tools/search_files")
async def search_files_tool(request: SearchFilesRequest):
    """Search for files containing text"""
    result = filesystem_service.search_files(request.query, request.path, request.file_pattern)
    return result

@app.post("/tools/execute_code")
async def execute_code_tool(request: ExecuteCodeRequest):
    """Execute code in a sandboxed environment"""
    result = await code_exec_service.execute_code(request.language, request.code)
    return result

# New Tool endpoints for frontend integration
@app.post("/tools/search_web_authenticated")
async def tool_search_web(
    request: SearchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Search the web and save to history"""
    try:
        result = await web_search_service.search_web(request.query, max_results=5)

        # Save to search history
        from backend.models.search import SearchHistory
        search_record = SearchHistory(
            user_id=current_user.id,
            query=request.query,
            search_type="web_search",
            results={"results": result}
        )
        db.add(search_record)
        db.commit()

        return {"success": True, "result": result}
    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e)}

@app.post("/tools/navigate_to_authenticated")
async def tool_navigate_to(
    request: NavigateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Navigate to a URL and get its content, save to history"""
    try:
        result = await web_search_service.navigate_to(request.url)

        # Save to search history
        from backend.models.search import SearchHistory
        search_record = SearchHistory(
            user_id=current_user.id,
            query=request.url,
            search_type="navigate_to",
            results=result
        )
        db.add(search_record)
        db.commit()

        return {"success": True, "result": result}
    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e)}

@app.post("/tools/read_file_authenticated")
async def tool_read_file(request: FileReadRequest, current_user: User = Depends(get_current_user)) -> Dict[str, Any]:
    """Read a file"""
    try:
        result = filesystem_service.read_file(request.path)
        return {"success": True, "result": result}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/tools/write_file_authenticated")
async def tool_write_file(request: FileWriteRequest, current_user: User = Depends(get_current_user)) -> Dict[str, Any]:
    """Write to a file"""
    try:
        result = filesystem_service.write_file(request.path, request.content)
        return {"success": True, "result": result}
    except Exception as e:
        return {"success": False, "error": str(e)}

# Search history endpoints
@app.get("/api/v1/search-history")
async def get_search_history(
    category: Optional[str] = None,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get search history for the current user, optionally filtered by category"""
    from backend.models.search import SearchHistory

    query = db.query(SearchHistory).filter(SearchHistory.user_id == current_user.id)

    if category:
        query = query.filter(SearchHistory.category == category)

    searches = query.order_by(SearchHistory.created_at.desc()).limit(limit).all()
    return searches

@app.get("/api/v1/search-categories")
async def get_search_categories(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get unique search categories for the current user"""
    from backend.models.search import SearchHistory
    from sqlalchemy import distinct

    categories = db.query(distinct(SearchHistory.category)).filter(
        SearchHistory.user_id == current_user.id,
        SearchHistory.category.isnot(None)
    ).all()

    return [cat[0] for cat in categories if cat[0]]

# Include routers
app.include_router(auth.router, prefix=f"/api/{settings.API_VERSION}")
app.include_router(datasets.router, prefix=f"/api/{settings.API_VERSION}")
app.include_router(jobs.router, prefix=f"/api/{settings.API_VERSION}")
app.include_router(vector_search.router, prefix=f"/api/{settings.API_VERSION}")
app.include_router(github_repos.router, prefix=f"/api/{settings.API_VERSION}")
app.include_router(arxiv_papers.router, prefix=f"/api/{settings.API_VERSION}")
app.include_router(synthetic.router, prefix=f"/api/{settings.API_VERSION}")
app.include_router(websocket_router)

# Serve frontend static files
frontend_dist = Path(__file__).parent / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="static")

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    init_db()
    print(f"✅ {settings.APP_NAME} API server starting...")
    print(f"📡 WebSocket endpoint: ws://localhost:{settings.BACKEND_PORT}/ws")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "app": settings.APP_NAME,
        "version": settings.API_VERSION,
        "status": "running",
        "api_docs": f"/docs",
        "websocket": f"/ws"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.get("/api/v1/llm/providers")
async def get_llm_providers():
    """Get available LLM providers and their status"""
    from backend.services.llm_service import llm_service
    
    available = llm_service.get_available_providers()
    return {
        "available_providers": available,
        "default_provider": llm_service.default_provider,
        "providers": {
            "openai": {
                "available": llm_service.is_available("openai"),
                "models": {
                    "embedding": "text-embedding-3-small",
                    "chat": "gpt-4o-mini"
                }
            },
            "perplexity": {
                "available": llm_service.is_available("perplexity"),
                "models": {
                    "chat": "llama-3.1-sonar-small-128k-online"
                }
            },
            "grok": {
                "available": llm_service.is_available("grok"),
                "models": {
                    "chat": "grok-beta"
                }
            },
            "gemini": {
                "available": llm_service.is_available("gemini"),
                "models": {
                    "embedding": "embedding-001",
                    "chat": "gemini-pro"
                }
            }
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "web_app:app",
        host=settings.BACKEND_HOST,
        port=settings.BACKEND_PORT,
        reload=settings.DEBUG
    )