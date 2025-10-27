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
  raise ValueError("MCP_AUTH_TOKEN environment variable is required. "
                   "Please set it to a cryptographically secure token.")

auth = StaticTokenVerifier(tokens={
    auth_token: {
        "client_id": "hello-world-client",
        "scopes": ["read", "write"]
    }
})

mcp = FastMCP(name="Hello World MCP Server", auth=auth)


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
                max-width: 600px;
                margin: 0 auto;
                padding: 60px 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                color: rgba(255, 255, 255, 0.95);
            }
            h1 { 
                margin: 0 0 8px 0; 
                font-size: 1.8em; 
                font-weight: 500;
                letter-spacing: -0.02em;
            }
            h2 { 
                font-size: 0.85em; 
                font-weight: 500; 
                text-transform: uppercase; 
                letter-spacing: 0.1em; 
                opacity: 0.7;
                margin: 32px 0 8px 0;
            }
            p { 
                margin: 8px 0; 
                opacity: 0.85; 
                line-height: 1.5;
            }
            .endpoint {
                background: rgba(255, 255, 255, 0.12);
                padding: 10px 12px;
                border-radius: 6px;
                margin: 8px 0;
                font-family: 'SF Mono', Monaco, 'Courier New', monospace;
                font-size: 0.9em;
            }
            a { 
                color: rgba(255, 255, 255, 0.9); 
                text-decoration: none; 
                border-bottom: 1px solid rgba(255, 255, 255, 0.3);
            }
            a:hover { 
                border-bottom-color: rgba(255, 255, 255, 0.8);
            }
        </style>
    </head>
    <body>
        <h1>Hello World MCP Server</h1>
        <p>Model Context Protocol server built with FastMCP.</p>
        
        <h2>MCP Endpoint</h2>
        <div class="endpoint">http://localhost/mcp</div>
        
        <h2>Available Tools</h2>
        <p><strong>hello_world</strong> — Returns a friendly greeting message</p>
        
        <h2>Health Check</h2>
        <div class="endpoint">http://localhost/health</div>
        
        <h2>Resources</h2>
        <p>
            <a href="https://gofastmcp.com/" target="_blank">FastMCP Docs</a> • 
            <a href="https://modelcontextprotocol.io/" target="_blank">MCP Spec</a>
        </p>
    </body>
    </html>
    """
  return HTMLResponse(content=html_content)


if __name__ == "__main__":
  mcp.run(transport="http", host="0.0.0.0", port=80, path="/mcp")
