"""
FastAPI web application for Donatello MCP
Provides REST API and WebSocket endpoints for the frontend
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.config import settings
from backend.database.connection import init_db
from backend.api import auth, datasets, jobs, vector_search
from backend.websocket import routes as ws_routes

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="Collaborative dataset scraper with real-time collaboration",
    version=settings.API_VERSION
)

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
app.include_router(ws_routes.router)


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
