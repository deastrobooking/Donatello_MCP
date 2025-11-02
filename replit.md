# Dataset Scraper MCP Server

## Overview

A comprehensive web scraping and dataset creation system with MCP (Model Context Protocol) integration for LLMs. This server provides advanced tools to scrape GitHub repositories, Arxiv papers, and process custom files (PDFs, images) into high-quality datasets stored in Parquet and JSONL formats.

**Production-Ready Features**:
- GitHub repository scraping with code extraction
- Arxiv paper search and PDF parsing
- PDF and image processing with OCR support
- LLM-based data verification and cleaning
- Human review and approval workflow
- Multi-format storage (Parquet + JSONL)

**Key Features**:
- HTTP transport accessible at `http://localhost:8000/mcp/`
- Bearer token authentication for secure access
- 6 comprehensive MCP tools for dataset creation
- Automated data processing pipeline
- Review system for quality control
- Support for multiple data sources and file types

## User Preferences

Preferred communication style: Simple, everyday language.

## Recent Changes

**November 02, 2025**: Major feature expansion - Dataset Scraper System
- Built comprehensive web scraping system for GitHub and Arxiv
- Implemented PDF and image parsing with OCR support
- Added LLM integration for data verification and cleaning
- Created data processing pipeline with Parquet and JSONL storage
- Implemented human review and approval workflow
- Added 6 MCP tools: scrape_github_repository, search_arxiv_papers, process_custom_files, list_pending_reviews, approve_dataset, get_dataset_info
- Installed dependencies: PyGithub, arxiv, pdfplumber, pytesseract, pandas, pyarrow
- Created modular architecture with scrapers, parsers, processors, LLM integration, and storage
- Updated documentation and configuration

**October 22, 2025**: Initial implementation completed
- Created secure MCP server with FastMCP 2.0
- Implemented bearer token authentication using StaticTokenVerifier
- Configured Uvicorn ASGI server on port 8000

## System Architecture

### Server Framework
- **FastMCP 2.0**: Core framework for building MCP-compliant servers with built-in HTTP transport and tool registration
- **ASGI Application Pattern**: Uses Starlette/FastAPI-compatible ASGI app structure for production deployment
- **Entry Point**: `app.py` - ASGI application for Uvicorn deployment

### Data Processing Pipeline
- **Modular Architecture**: Separated concerns with scrapers, parsers, processors, LLM integration, and storage
- **Source Modules**:
  - `src/scrapers/` - GitHub and Arxiv scrapers with async support
  - `src/parsers/` - PDF and image parsers with OCR capabilities
  - `src/processors/` - Complete data processing pipeline
  - `src/llm/` - LLM-based data verification and cleaning
  - `src/storage/` - Multi-format dataset storage (Parquet + JSONL)

### Data Sources & Processing
- **GitHub Scraper**: Repository code extraction, README parsing, metadata collection
- **Arxiv Scraper**: Paper search, metadata extraction, PDF download and parsing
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

### MCP Tools (6 Total)
1. **scrape_github_repository**: GitHub repo → dataset
2. **search_arxiv_papers**: Arxiv search → dataset
3. **process_custom_files**: PDFs/images → dataset
4. **list_pending_reviews**: View datasets awaiting approval
5. **approve_dataset**: Finalize reviewed datasets
6. **get_dataset_info**: Dataset statistics and metadata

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