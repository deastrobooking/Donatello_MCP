"""
Backend configuration with environment variables
"""
import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Donatello MCP"
    DEBUG: bool = True
    API_VERSION: str = "v1"

    # Server
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8080

    # Security
    SECRET_KEY: str = os.getenv("SESSION_SECRET", "dev-secret-change-in-production")
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./donatello.db")

    # Redis (for background jobs and WebSocket)
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # External APIs
    GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "")
    
    # LLM API Keys
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    PERPLEXITY_API_KEY: str = os.getenv("PERPLEXITY_API_KEY", "")
    GROK_API_KEY: str = os.getenv("GROK_API_KEY", "")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    
    # Arxiv (no key needed but added for consistency)
    ARXIV_ENABLED: bool = True
    
    # Default LLM provider
    DEFAULT_LLM_PROVIDER: str = os.getenv("DEFAULT_LLM_PROVIDER", "openai")

    # CORS settings - allow all localhost ports for development
    CORS_ORIGINS: list = [
        "http://localhost:5000",
        "http://127.0.0.1:5000",
        "http://0.0.0.0:5000",
        "*"  # Allow all origins in development
    ]

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()