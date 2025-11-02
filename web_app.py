"""
FastAPI web application for Donatello MCP
Provides REST API and WebSocket endpoints for the frontend
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.config import settings
from backend.database.connection import init_db
from backend.api import auth, datasets, jobs, vector_search
from backend.websocket.routes import router as websocket_router
from src.tier1.web_search import WebSearchService
from src.tier1.filesystem import FilesystemService
from src.tier1.code_exec import CodeExecutionService
from pydantic import BaseModel
from typing import Optional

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

# Include routers
app.include_router(auth.router, prefix=f"/api/{settings.API_VERSION}")
app.include_router(datasets.router, prefix=f"/api/{settings.API_VERSION}")
app.include_router(jobs.router, prefix=f"/api/{settings.API_VERSION}")
app.include_router(vector_search.router, prefix=f"/api/{settings.API_VERSION}")
app.include_router(websocket_router)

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

# Tier 1 API Endpoints
@app.post("/tools/search_web")
async def search_web(request: SearchWebRequest):
    """Search the web using DuckDuckGo"""
    result = await web_search_service.search_web(request.query, request.max_results)
    return {"results": result}

@app.post("/tools/navigate_to")
async def navigate_to(request: NavigateToRequest):
    """Fetch and parse content from a URL"""
    result = await web_search_service.navigate_to(request.url)
    return result

@app.post("/tools/read_file")
async def read_file(request: ReadFileRequest):
    """Read a file from the workspace"""
    result = filesystem_service.read_file(request.path)
    return result

@app.post("/tools/write_file")
async def write_file(request: WriteFileRequest):
    """Write content to a file in the workspace"""
    result = filesystem_service.write_file(request.path, request.content)
    return result

@app.post("/tools/list_directory")
async def list_directory(request: ListDirectoryRequest):
    """List files and directories"""
    result = filesystem_service.list_directory(request.path, request.recursive)
    return result

@app.post("/tools/search_files")
async def search_files(request: SearchFilesRequest):
    """Search for files containing text"""
    result = filesystem_service.search_files(request.query, request.path, request.file_pattern)
    return result

@app.post("/tools/execute_code")
async def execute_code(request: ExecuteCodeRequest):
    """Execute code in a sandboxed environment"""
    result = await code_exec_service.execute_code(request.language, request.code)
    return result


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


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "web_app:app",
        host=settings.BACKEND_HOST,
        port=settings.BACKEND_PORT,
        reload=settings.DEBUG
    )