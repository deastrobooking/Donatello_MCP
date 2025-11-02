# Donatello MCP - Collaborative Dataset Scraper

## Overview

A full-stack collaborative web scraping and dataset creation platform combining MCP (Model Context Protocol) integration for AI assistants with a modern web interface for human teams. Create high-quality datasets from GitHub repositories, Arxiv papers, and custom files (PDFs, images) with real-time collaboration, automated verification, and multi-user workflow management.

**Three-Tier Architecture**:
1. **MCP Server** (port 8000) - AI tool interface for LLMs
2. **FastAPI Backend** (port 8080) - Web API with REST + WebSocket
3. **React Frontend** (port 5000) - Interactive web application

**Production-Ready Features**:
- Multi-user collaboration with role-based permissions
- Real-time progress updates via WebSocket
- GitHub repository scraping with code extraction
- Arxiv paper search and PDF parsing
- PDF and image processing with OCR support
- LLM-based data verification and cleaning
- Threaded comments and annotations system
- Dataset versioning and approval workflow
- Multi-format storage (Parquet + JSONL)

## User Preferences

Preferred communication style: Simple, everyday language.

## Recent Changes

**November 02, 2025 (Latest)**: Enhanced GitHub & Arxiv Services - Production-Ready API Integration
- Built production-ready GitHub service with advanced repository tracking
  - Recent repository monitoring with configurable time windows (1-168 hours)
  - Automatic categorization by frameworks, tools, and purpose (web, ml, data, devtools, async, cli, api, library)
  - License filtering for open-source compliance (MIT, Apache, BSD, ISC, etc.)
  - README fetching for improved categorization accuracy
  - Rate limiting with automatic backoff and retry logic
  - Support for Python, JavaScript, TypeScript, Go, Rust
- Built production-ready Arxiv service following official API guidelines
  - Field-specific search (title, author, abstract, category)
  - Advanced paging with automatic pagination handling
  - 3-second rate limiting as recommended by Arxiv
  - Recent papers tracking (last 1-30 days)
  - Sort by relevance, last updated, or submission date
  - Comprehensive category support (cs.*, math.*, physics.*, q-fin.*)
- Added 3 new MCP tools: get_recent_github_repos, search_arxiv_advanced, get_recent_arxiv_papers
- Added 5 new backend API endpoints: /github/recent, /github/categorize, /arxiv/search, /arxiv/recent, /arxiv/paper/{id}
- Created comprehensive documentation in ENHANCED_SERVICES.md
- Upgraded MCP server to v4.0.0 with 17 total tools
- Fixed critical bug in GitHub categorize endpoint (now fetches real metadata instead of placeholders)
- All features architect-reviewed and approved

**November 02, 2025**: Tier 1 APIs - Essential AI Assistant Capabilities
- Added comprehensive Tier 1 API suite to MCP server (8 new tools)
- Implemented Web Search & Navigation: search_web(), navigate_to()
  - DuckDuckGo integration for real-time web search
  - HTML content fetching and parsing with BeautifulSoup4
- Implemented Filesystem Access: read_file(), write_file(), list_directory(), search_files()
  - Safe filesystem operations with workspace constraints
  - Full-text search across project files
- Implemented Code Execution: execute_code(), install_package()
  - Sandboxed execution for Python, JavaScript, and Shell
  - 30-second timeouts and output limits for safety
- Added comprehensive testing suite for authentication (12 tests, all passing)
- Created detailed documentation in TIER1_APIS.md
- Upgraded MCP server to v3.0.0 with 14 total tools
- Installed: pytest, pytest-asyncio, duckduckgo-search

**November 02, 2025**: Postgres + Vector Store Integration
- Migrated from SQLite to PostgreSQL with Replit's managed database
- Enabled pgvector extension for vector similarity search
- Created vector store models: DatasetEmbedding and ComplianceCheck
- Implemented LLM service for embeddings and compliance checking
- Added semantic search API with cosine similarity
- Built LLM-powered compliance checking with context-aware analysis
- Created HNSW indexes for fast vector similarity queries
- Integrated OpenAI embeddings (text-embedding-3-small, 1536 dimensions)
- Added vector search endpoints at `/api/v1/vector/`
- Installed: pgvector, openai, tiktoken

**November 02, 2025**: Full-Stack Web Application
- Created FastAPI backend (port 8080) with REST API and WebSocket support
- Built React TypeScript frontend (port 5000) with Vite
- Implemented user authentication with JWT tokens (Argon2 hashing)
- Added role-based access control (Collector, Reviewer, Approver, Admin)
- Created database models for users, datasets, jobs, annotations, comments
- Set up real-time WebSocket connection manager for live updates
- Implemented API endpoints for datasets, jobs, and authentication
- Created login page and dashboard with protected routes
- Configured Vite to work with Replit's proxy environment
- Installed dependencies: FastAPI, SQLAlchemy, Alembic, Redis, Celery
- Frontend libraries: React Router, TanStack Query, Zustand, Socket.IO, Axios

**November 02, 2025**: Dataset Scraper System
- Built comprehensive web scraping system for GitHub and Arxiv
- Implemented PDF and image parsing with OCR support
- Added LLM integration for data verification and cleaning
- Created data processing pipeline with Parquet and JSONL storage
- Implemented human review and approval workflow
- Added 6 MCP tools for AI assistants
- Created modular architecture with scrapers, parsers, processors, LLM integration, and storage

**October 22, 2025**: Initial implementation
- Created secure MCP server with FastMCP 2.0
- Implemented bearer token authentication
- Configured Uvicorn ASGI server on port 8000

## System Architecture

### Three-Server Design
1. **MCP Server** (`app.py`, port 8000)
   - FastMCP 2.0 for AI assistant integration
   - **17 MCP Tools** (v4.0.0):
     - **Dataset Scraping (6)**: scrape_github_repository, search_arxiv_papers, process_custom_files, list_pending_reviews, approve_dataset, get_dataset_info
     - **Tier 1 APIs (8)**: search_web, navigate_to, read_file, write_file, list_directory, search_files, execute_code, install_package
     - **Enhanced Services (3)**: get_recent_github_repos, search_arxiv_advanced, get_recent_arxiv_papers
   - Bearer token authentication
   - HTTP transport at `/mcp/`
   - Health check at `/health`

2. **FastAPI Backend** (`web_app.py`, port 8080)
   - REST API at `/api/v1/`
   - WebSocket endpoint at `/ws`
   - JWT authentication with role-based permissions
   - Background job queue for long-running scrapes
   - PostgreSQL database with pgvector extension
   - Vector similarity search with HNSW indexes
   - LLM-powered compliance checking
   - CORS enabled for frontend communication

3. **React TypeScript Frontend** (`frontend/`, port 5000)
   - Vite dev server with HMR
   - React Router for SPA navigation
   - TanStack Query for server state management
   - Zustand for client state management
   - Real-time WebSocket client
   - Axios API client with interceptors
   - Protected routes with authentication

### Data Processing Pipeline
- **Modular Architecture**: Separated concerns with scrapers, parsers, processors, LLM integration, and storage
- **Source Modules**:
  - `src/scrapers/` - GitHub and Arxiv scrapers with async support
  - `src/parsers/` - PDF and image parsers with OCR capabilities
  - `src/processors/` - Complete data processing pipeline
  - `src/llm/` - LLM-based data verification and cleaning
  - `src/storage/` - Multi-format dataset storage (Parquet + JSONL)

### Data Sources & Processing
- **GitHub Service** (`src/services/github_service.py`):
  - Recent repository tracking with time-based filtering (1-168 hours)
  - Automatic categorization by frameworks/tools (web, ml, data, devtools, async, cli, api, library)
  - License filtering for open-source compliance
  - README fetching for improved accuracy
  - Rate limiting with automatic backoff (5,000 requests/hour authenticated)
  - Repository code extraction and metadata collection
- **Arxiv Service** (`src/services/arxiv_service.py`):
  - Field-specific search (title, author, abstract, category)
  - Official API compliance with 3-second rate limiting
  - Advanced paging support (up to 30,000 results)
  - Recent papers tracking (1-30 days back)
  - Sort by relevance, date, or submission
  - Paper search, metadata extraction, PDF download and parsing
- **PDF Parser**: Text extraction, table detection, OCR for scanned documents (pdfplumber, pytesseract)
- **Image Parser**: OCR text extraction, image metadata analysis (Pillow, pytesseract)

### LLM Integration
- **Data Verification**: Quality scoring, issue detection, completeness checks
- **Data Cleaning**: Automated normalization, error correction, format standardization
- **Data Expansion**: Contextual enrichment, related concepts, technical details
- **Fallback Processing**: Rule-based processing when LLM API is unavailable

### Storage System
- **Parquet Format**: Primary storage for efficient training (columnar, compressed, schema-enforced)
- **JSONL Format**: Secondary storage for human inspection (line-by-line, readable, debuggable)
- **Review System**: Pending review directory, approval workflow, quality tracking
- **Data Directories**: Organized structure (parquet/, jsonl/, review/, pdfs/)

### Authentication & Security
- **Bearer Token Authentication**: StaticTokenVerifier from FastMCP's JWT auth providers
- **Environment-Based Secrets**: SESSION_SECRET, GITHUB_TOKEN, LLM_API_KEY stored securely
- **API Key Management**: Optional GitHub and LLM API keys for enhanced functionality

### MCP Tools (17 Total)

**Dataset Scraping Tools (6)**:
1. **scrape_github_repository**: GitHub repo → dataset
2. **search_arxiv_papers**: Arxiv search → dataset
3. **process_custom_files**: PDFs/images → dataset
4. **list_pending_reviews**: View datasets awaiting approval
5. **approve_dataset**: Finalize reviewed datasets
6. **get_dataset_info**: Dataset statistics and metadata

**Tier 1 API Tools (8)**:
7. **search_web**: Real-time web search with DuckDuckGo
8. **navigate_to**: Fetch and parse webpage content
9. **read_file**: Read file contents with metadata
10. **write_file**: Create or overwrite files
11. **list_directory**: List files and folders (recursive option)
12. **search_files**: Full-text search across files
13. **execute_code**: Sandboxed code execution (Python/JS/Shell)
14. **install_package**: Install packages for Python/JavaScript

**Enhanced Services Tools (3)**:
15. **get_recent_github_repos**: Track recently updated repositories with categorization
16. **search_arxiv_advanced**: Field-specific Arxiv search (title, author, abstract, category)
17. **get_recent_arxiv_papers**: Get recent paper submissions by category

### Deployment Architecture
- **Uvicorn ASGI Server**: Production-ready async server on port 8000
- **Health Monitoring**: `/health` endpoint for uptime monitoring
- **Welcome Page**: Root endpoint with server information

## External Dependencies

### Core Framework
- **fastmcp**: FastMCP framework providing MCP server capabilities, HTTP transport, and authentication primitives
- **uvicorn**: High-performance ASGI server for running the application in production
- **starlette**: Web framework providing HTTP routing and response handling

### Web Scraping
- **PyGithub**: GitHub API client for repository access
- **arxiv**: Arxiv API client for academic paper search
- **beautifulsoup4**: HTML/XML parsing for web scraping
- **aiohttp**, **httpx**: Async HTTP clients for API calls
- **requests**: Synchronous HTTP client

### File Processing
- **pdfplumber**: PDF parsing with table extraction
- **PyPDF2**: PDF text extraction and metadata
- **pdf2image**: Convert PDF pages to images
- **pytesseract**: OCR text extraction from images
- **Pillow**: Image processing and manipulation

### Data Storage
- **pandas**: Data manipulation and DataFrame operations
- **pyarrow**: Parquet file format support for efficient storage

### Supporting Libraries
- **python-dotenv**: Environment variable management
- **cryptography**: Secure token generation and validation
- **lxml**: XML/HTML parsing backend

## Important Resources

- [Model Context Protocol Documentation](https://modelcontextprotocol.io/llms.txt)
- [FastMCP Documentation](https://gofastmcp.com/llms.txt)