"""
ASGI Application Entry Point

This module creates the ASGI application for deployment with Uvicorn.
Run with: uvicorn app:app --host 0.0.0.0 --port 8000
"""

import os
from fastmcp import FastMCP
from fastmcp.server.auth.providers.jwt import StaticTokenVerifier
from starlette.responses import JSONResponse
from dotenv import load_dotenv

load_dotenv()

auth_token = os.getenv("MCP_AUTH_TOKEN")

if not auth_token:
    raise ValueError(
        "MCP_AUTH_TOKEN environment variable is required. "
        "Please set it to a cryptographically secure token."
    )

auth = StaticTokenVerifier(
    tokens={
        auth_token: {
            "client_id": "hello-world-client",
            "scopes": ["read", "write"]
        }
    }
)

mcp = FastMCP(
    name="Hello World MCP Server",
    auth=auth
)

@mcp.tool()
async def hello_world(name: str = "World") -> str:
    """
    Returns a friendly greeting message.
    
    Args:
        name: The name to greet (default: "World")
    
    Returns:
        A personalized greeting message
    """
    return f"Hello, {name}! Welcome to FastMCP 🚀"

@mcp.custom_route("/health", methods=["GET"])
async def health_check(request):
    """Health check endpoint for monitoring"""
    return JSONResponse({
        "status": "healthy",
        "service": "hello-world-mcp-server",
        "version": "1.0.0"
    })

app = mcp.http_app(path="/mcp")
