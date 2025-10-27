"""
Secure Hello World MCP Server

A simple MCP server demonstrating:
- HTTP transport with bearer token authentication
- Basic tool implementation
- Health check endpoint
- Secure secret management
"""

import os
from fastmcp import FastMCP, Context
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

@mcp.custom_route("/", methods=["GET"])
async def welcome(request):
    """Welcome page with server information"""
    from starlette.responses import HTMLResponse
    
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Hello World MCP Server</title>
        <style>
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
                max-width: 800px;
                margin: 50px auto;
                padding: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
            }
            .container {
                background: rgba(255, 255, 255, 0.1);
                backdrop-filter: blur(10px);
                border-radius: 20px;
                padding: 40px;
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
            }
            h1 { margin-top: 0; font-size: 2.5em; }
            .endpoint {
                background: rgba(255, 255, 255, 0.2);
                padding: 15px;
                border-radius: 10px;
                margin: 20px 0;
                font-family: 'Courier New', monospace;
            }
            .info { margin: 15px 0; line-height: 1.6; }
            a { color: #ffd700; text-decoration: none; font-weight: bold; }
            a:hover { text-decoration: underline; }
            .emoji { font-size: 1.2em; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1><span class="emoji">🚀</span> Hello World MCP Server</h1>
            <p class="info">Welcome! This is a Model Context Protocol (MCP) server built with FastMCP.</p>
            
            <h2>MCP Endpoint</h2>
            <div class="endpoint">http://localhost:8000/mcp</div>
            <p class="info">Connect your MCP client to this endpoint with bearer token authentication.</p>
            
            <h2>Available Tools</h2>
            <p class="info"><strong>hello_world</strong> - Returns a friendly greeting message</p>
            
            <h2>Other Endpoints</h2>
            <div class="endpoint">http://localhost:8000/health</div>
            <p class="info">Health check endpoint for monitoring server status</p>
            
            <h2>Resources</h2>
            <p class="info">
                <a href="https://gofastmcp.com/" target="_blank">FastMCP Documentation</a> •
                <a href="https://modelcontextprotocol.io/" target="_blank">MCP Specification</a>
            </p>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="0.0.0.0",
        port=8000,
        path="/mcp"
    )
