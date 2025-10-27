# Hello World MCP Server

## Overview

This is a Model Context Protocol (MCP) server built with FastMCP 2.0, demonstrating how to create a secure, remotely accessible MCP service. The server exposes a simple greeting tool via HTTP transport with bearer token authentication. 

**Development Focus**: This implementation uses `StaticTokenVerifier` for development and testing. It serves as a reference implementation and learning resource for building MCP servers with HTTP transport.

**Key Features**:
- HTTP transport accessible at `http://localhost:8000/mcp/`
- Bearer token authentication for secure access
- Health check endpoint for monitoring
- Example client code demonstrating proper usage
- Clear documentation for production deployment upgrades

## User Preferences

Preferred communication style: Simple, everyday language.

## Recent Changes

**October 22, 2025**: Initial implementation completed
- Created secure MCP server with FastMCP 2.0
- Implemented bearer token authentication using StaticTokenVerifier
- Added hello_world tool for demonstration
- Created comprehensive documentation with security best practices
- Built working client example with proper error handling
- Configured Uvicorn ASGI server on port 8000

## System Architecture

### Server Framework
- **FastMCP 2.0**: Core framework for building MCP-compliant servers with built-in HTTP transport and tool registration
- **ASGI Application Pattern**: Uses Starlette/FastAPI-compatible ASGI app structure for production deployment
- **Dual Entry Points**: 
  - `app.py` - ASGI application for Uvicorn deployment (production)
  - `server.py` - Direct server module (development/testing)

### Authentication & Security
- **Bearer Token Authentication**: Implements StaticTokenVerifier from FastMCP's JWT auth providers
- **Token-Based Authorization**: Each token maps to a client_id with specific scopes (read/write)
- **Environment-Based Secrets**: Authentication tokens stored in environment variables (`MCP_AUTH_TOKEN`), never hardcoded
- **Cryptographic Token Generation**: Recommends using `secrets.token_hex(32)` for secure token creation

### MCP Protocol Implementation
- **Tool Registration**: Uses `@mcp.tool()` decorator for exposing callable functions to MCP clients
- **Tool Schema**: Automatic schema generation from Python function signatures and docstrings
- **HTTP Transport**: Server accessible via URL endpoint (`/mcp/`) rather than stdio transport
- **Custom Routes**: Supports additional HTTP endpoints (e.g., `/health`) via `@mcp.custom_route()` decorator

### Deployment Architecture
- **Uvicorn ASGI Server**: Production-ready async server for serving the FastMCP application
- **Port Configuration**: Binds to `0.0.0.0:8000` for network accessibility
- **Health Monitoring**: Dedicated health check endpoint for uptime monitoring and load balancer integration

## External Dependencies

### Core Framework
- **fastmcp**: FastMCP framework providing MCP server capabilities, HTTP transport, and authentication primitives

### Web Server
- **uvicorn**: High-performance ASGI server for running the application in production environments
- **starlette**: Web framework (dependency of FastMCP) providing HTTP routing and response handling

### Supporting Libraries
- **python-dotenv**: Environment variable management for loading `.env` files during development
- **cryptography**: Underlying cryptographic library for secure token generation and validation

### Client Integration
- **fastmcp.Client**: MCP client library (shown in `client_example.py`) for connecting to and interacting with MCP servers
- Clients authenticate using bearer tokens in HTTP headers
- Async/await pattern for all client-server interactions

## Important Resources

- [Model Context Protocol Documentation](https://modelcontextprotocol.io/llms.txt)
- [FastMCP Documentation](https://gofastmcp.com/llms.txt)