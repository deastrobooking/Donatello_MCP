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
    
    Use tools to perform actions and computations for the LLM.
    Learn more: https://gofastmcp.com/servers/tools
    """
    return f"Hello, {name}! Welcome to FastMCP 🚀"


@mcp.tool()
async def calculate_sum(numbers: list[int]) -> int:
    """
    Calculates the sum of a list of numbers.
    
    Tools can accept complex types like lists and dicts.
    Learn more: https://gofastmcp.com/servers/tools
    """
    return sum(numbers)


@mcp.resource("data://server-info")
async def get_server_info() -> dict:
    """
    Provides server configuration and status information.
    
    Resources give LLMs read-only access to data and files.
    Learn more: https://gofastmcp.com/servers/resources
    """
    return {
        "name": "Hello World MCP Server",
        "version": "1.0.0",
        "features": ["tools", "resources", "prompts"],
        "status": "operational"
    }


@mcp.resource("data://config/{key}")
async def get_config_value(key: str) -> str:
    """
    Retrieves a configuration value by key.
    
    Resource templates allow dynamic URIs with parameters.
    Learn more: https://gofastmcp.com/servers/resources#resource-templates
    """
    config = {
        "theme": "minimalist",
        "environment": "production",
        "debug": "false"
    }
    return config.get(key, f"No configuration found for key: {key}")


@mcp.prompt()
async def code_review_prompt(language: str, code: str) -> str:
    """
    Generates a prompt for code review in a specific language.
    
    Prompts are reusable message templates for structured LLM interactions.
    Learn more: https://gofastmcp.com/servers/prompts
    """
    return f"Please review the following {language} code for best practices, bugs, and improvements:\n\n```{language}\n{code}\n```"


@mcp.prompt()
async def summarize_prompt(text: str, max_words: int = 100) -> str:
    """
    Generates a prompt to summarize text within a word limit.
    
    Prompts can have parameters with defaults for flexible templates.
    Learn more: https://gofastmcp.com/servers/prompts
    """
    return f"Please summarize the following text in {max_words} words or less:\n\n{text}"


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
    from pathlib import Path
    
    html_path = Path(__file__).parent / "welcome.html"
    html_content = html_path.read_text()
    
    # Get the development URL from environment or request
    dev_domain = os.getenv("REPLIT_DEV_DOMAIN", "localhost")
    protocol = "https" if dev_domain != "localhost" else "http"
    base_url = f"{protocol}://{dev_domain}"
    
    # Replace placeholders with actual URLs
    html_content = html_content.replace("{{MCP_URL}}", f"{base_url}/mcp")
    html_content = html_content.replace("{{HEALTH_URL}}", f"{base_url}/health")
    
    return HTMLResponse(content=html_content)

app = mcp.http_app(path="/mcp")
