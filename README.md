# Hello World MCP Server

A secure Model Context Protocol (MCP) server built with FastMCP, demonstrating HTTP transport with bearer token authentication.

## Features

- **HTTP Transport**: Deploy as a remote MCP service accessible via URL
- **Bearer Token Authentication**: Secure authentication using cryptographically generated tokens
- **Simple Tool**: A `hello_world` tool that returns personalized greetings
- **Health Check**: Monitoring endpoint at `/health`
- **Development Ready**: Built with FastMCP 2.0 and Uvicorn ASGI server (see Production section for deployment guidance)

## Quick Start

### 1. Install Dependencies

Dependencies are already installed via `pyproject.toml`:
- `fastmcp` - FastMCP framework for building MCP servers
- `uvicorn` - ASGI server for production deployment
- `python-dotenv` - Environment variable management
- `cryptography` - Secure token generation

### 2. Set Authentication Token

The server uses the `MCP_AUTH_TOKEN` environment variable for authentication. This has been configured in Replit Secrets.

To generate a new token:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 3. Run the Server

The server is configured to run automatically via the workflow. You can also run it manually:

```bash
# Using Uvicorn (recommended for production)
uvicorn app:app --host 0.0.0.0 --port 5000

# Or using Python directly
python server.py
```

The server will be available at `http://0.0.0.0:5000/mcp/`

## Server Endpoints

### MCP Endpoint
- **URL**: `http://localhost:5000/mcp/` (or via your Replit URL)
- **Authentication**: Required (Bearer token)
- **Protocol**: MCP over HTTP

### Health Check
- **URL**: `http://localhost:5000/health`
- **Method**: GET
- **Authentication**: Not required
- **Response**:
```json
{
  "status": "healthy",
  "service": "hello-world-mcp-server",
  "version": "1.0.0"
}
```

## Available Tools

### hello_world

Returns a friendly greeting message.

**Parameters:**
- `name` (string, optional): The name to greet (default: "World")

**Returns:**
- A personalized greeting message

**Example:**
```python
result = await client.call_tool("hello_world", {"name": "Alice"})
greeting = result.content[0].text
# greeting = "Hello, Alice! Welcome to FastMCP 🚀"
```

## Using the Server

### Python Client Example

```python
import asyncio
from fastmcp import Client

async def main():
    # Your authentication token
    auth_token = "your-mcp-auth-token-here"
    
    # Connect to the MCP server with authentication
    async with Client(
        "http://localhost:5000/mcp/",
        auth=auth_token
    ) as client:
        # List available tools
        tools = await client.list_tools()
        for tool in tools:
            print(f"Tool: {tool.name} - {tool.description}")
        
        # Call the hello_world tool
        result = await client.call_tool(
            "hello_world",
            {"name": "World"}
        )
        print(f"Result: {result.content[0].text}")

if __name__ == "__main__":
    asyncio.run(main())
```

### cURL Example

```bash
# Set your auth token
export MCP_TOKEN="your-mcp-auth-token-here"

# Initialize the MCP connection
curl -X POST http://localhost:5000/mcp/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $MCP_TOKEN" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
      "protocolVersion": "2024-11-05",
      "capabilities": {},
      "clientInfo": {
        "name": "test-client",
        "version": "1.0.0"
      }
    }
  }'

# List available tools
curl -X POST http://localhost:8000/mcp/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $MCP_TOKEN" \
  -d '{
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/list",
    "params": {}
  }'

# Call the hello_world tool
curl -X POST http://localhost:8000/mcp/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $MCP_TOKEN" \
  -d '{
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
      "name": "hello_world",
      "arguments": {
        "name": "Alice"
      }
    }
  }'
```

## Security

### Authentication

This server uses **bearer token authentication** via the `StaticTokenVerifier` class. The authentication token is:

- Generated using cryptographically secure random generation
- Stored securely in environment variables (never in code)
- Required for all MCP endpoint requests
- Passed in the `Authorization` header as `Bearer <token>`

### Security Best Practices

✅ **What this server does:**
- Uses cryptographically secure tokens (64 hex characters)
- Stores secrets in environment variables
- Requires authentication for all MCP operations
- Provides health check endpoint for monitoring

⚠️ **For production deployments, consider:**
- Using HTTPS/TLS encryption (terminate TLS at reverse proxy)
- Implementing JWT-based authentication with RSA keys
- Adding rate limiting to prevent DoS attacks
- Implementing comprehensive logging and monitoring
- Using external OAuth providers (Auth0, WorkOS, Azure AD)
- Setting up proper CORS headers if needed for browser clients

### Development vs Production

⚠️ **Important**: This server uses `StaticTokenVerifier` which is designed for **development and testing only**. It stores tokens in plain text and should never be used in production environments.

For production deployments:

1. **Use JWT with RSA keys:**
```python
from fastmcp.server.auth.providers.jwt import JWTVerifier

auth = JWTVerifier(
    jwks_uri="https://your-auth-provider.com/.well-known/jwks.json",
    issuer="https://your-auth-provider.com",
    audience="your-production-server"
)
```

2. **Or use external OAuth providers:**
```python
from fastmcp.server.auth.providers.workos import AuthKitProvider

auth = AuthKitProvider(
    authkit_domain="https://your-project.authkit.app",
    base_url="https://your-production-server.com"
)
```

## Project Structure

```
.
├── app.py              # ASGI application for Uvicorn
├── server.py           # Standalone server runner
├── README.md           # This file
├── pyproject.toml      # Python dependencies
└── .gitignore          # Git ignore rules (includes .env)
```

## Resources

- **FastMCP Documentation**: https://gofastmcp.com/
- **MCP Protocol Specification**: https://modelcontextprotocol.io/
- **FastMCP Authentication Guide**: https://gofastmcp.com/servers/auth/authentication
- **HTTP Deployment Guide**: https://gofastmcp.com/deployment/http

## License

This is a demonstration project built for learning purposes.
