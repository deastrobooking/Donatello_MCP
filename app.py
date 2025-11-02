"""
ASGI Application Entry Point

This module creates the ASGI application for deployment with Uvicorn.
Run with: uvicorn app:app --host 0.0.0.0 --port 8000
"""

import os
from typing import Optional
from fastmcp import FastMCP
from fastmcp.server.auth.providers.jwt import StaticTokenVerifier
from starlette.responses import JSONResponse
from dotenv import load_dotenv
import json

from src.processors.pipeline import DataPipeline
from src.storage.dataset_storage import DatasetStorage
from src.tier1 import WebSearchService, FilesystemService, CodeExecutionService
from src.services.github_service import GitHubService
from src.services.arxiv_service import ArxivService

load_dotenv()

auth_token = os.getenv("SESSION_SECRET")

if not auth_token:
    raise ValueError(
        "SESSION_SECRET environment variable is required. "
        "Please set it to a cryptographically secure token."
    )

auth = StaticTokenVerifier(
    tokens={
        auth_token: {
            "client_id": "replit-client",
            "scopes": ["read", "write"]
        }
    }
)

mcp = FastMCP(
    name="Dataset Scraper MCP Server",
    auth=auth
)

# Initialize pipeline and storage
pipeline = DataPipeline()
storage = DatasetStorage()

# Initialize Tier 1 API services
web_search = WebSearchService()
filesystem = FilesystemService()
code_exec = CodeExecutionService()

# Initialize enhanced services
github_service = GitHubService()
arxiv_service = ArxivService()

@mcp.tool()
async def scrape_github_repository(
    repo_name: str,
    verify_with_llm: bool = False,
    save_for_review: bool = True
) -> str:
    """
    Scrape a GitHub repository and create a dataset.

    Args:
        repo_name: Repository name in format 'owner/repo' (e.g., 'python/cpython')
        verify_with_llm: Use LLM to verify data quality (requires LLM_API_KEY)
        save_for_review: Save to review directory for approval before finalizing

    Returns:
        JSON string with processing results and file paths
    """
    result = await pipeline.process_github_repo(
        repo_name,
        verify_with_llm=verify_with_llm,
        save_for_review=save_for_review
    )
    return json.dumps(result, indent=2)


@mcp.tool()
async def search_arxiv_papers(
    query: str,
    max_results: int = 10,
    download_pdfs: bool = False,
    verify_with_llm: bool = False,
    save_for_review: bool = True
) -> str:
    """
    Search and scrape Arxiv papers to create a dataset.

    Args:
        query: Search query for Arxiv papers
        max_results: Maximum number of papers to retrieve (1-50)
        download_pdfs: Whether to download and parse PDFs
        verify_with_llm: Use LLM to verify data quality (requires LLM_API_KEY)
        save_for_review: Save to review directory for approval before finalizing

    Returns:
        JSON string with processing results and file paths
    """
    result = await pipeline.process_arxiv_papers(
        query,
        max_results=min(max_results, 50),
        download_pdfs=download_pdfs,
        verify_with_llm=verify_with_llm,
        save_for_review=save_for_review
    )
    return json.dumps(result, indent=2)


@mcp.tool()
async def process_custom_files(
    file_paths: list[str],
    dataset_name: str,
    verify_with_llm: bool = False,
    save_for_review: bool = True
) -> str:
    """
    Process custom PDF or image files into a dataset.

    Args:
        file_paths: List of file paths to process (PDFs or images)
        dataset_name: Name for the resulting dataset
        verify_with_llm: Use LLM to verify data quality (requires LLM_API_KEY)
        save_for_review: Save to review directory for approval before finalizing

    Returns:
        JSON string with processing results and file paths
    """
    result = await pipeline.process_custom_files(
        file_paths,
        dataset_name,
        verify_with_llm=verify_with_llm,
        save_for_review=save_for_review
    )
    return json.dumps(result, indent=2)


@mcp.tool()
async def list_pending_reviews() -> str:
    """
    List all datasets pending review and approval.

    Returns:
        JSON string with list of pending datasets
    """
    pending = storage.list_pending_reviews()
    return json.dumps(pending, indent=2)


@mcp.tool()
async def approve_dataset(
    review_file: str,
    save_format: str = "both"
) -> str:
    """
    Approve a dataset and save it to final storage.

    Args:
        review_file: Path to the review file to approve
        save_format: Format to save ('parquet', 'jsonl', or 'both')

    Returns:
        JSON string with saved file paths
    """
    result = storage.approve_dataset(review_file, save_format)
    return json.dumps(result, indent=2)


@mcp.tool()
async def get_dataset_info(dataset_path: str) -> str:
    """
    Get information about a stored dataset.

    Args:
        dataset_path: Path to the dataset file (Parquet or JSONL)

    Returns:
        JSON string with dataset statistics
    """
    try:
        if dataset_path.endswith('.parquet'):
            data = storage.load_from_parquet(dataset_path)
        elif dataset_path.endswith('.jsonl'):
            data = storage.load_from_jsonl(dataset_path)
        else:
            return json.dumps({"error": "Unsupported file format"})

        # Calculate statistics
        info = {
            "path": dataset_path,
            "num_items": len(data),
            "sample_item": data[0] if data else None,
            "fields": list(data[0].keys()) if data else []
        }

        return json.dumps(info, indent=2)
    except Exception as e:
        return json.dumps({"error": str(e)})


@mcp.tool()
async def search_web(query: str, max_results: int = 5) -> str:
    """
    Search the web for information (Tier 1 API).
    
    Args:
        query: Search query
        max_results: Maximum number of results (1-20)
    
    Returns:
        JSON string with search results including titles, URLs, and snippets
    """
    results = await web_search.search_web(query, max_results)
    return json.dumps(results, indent=2)


@mcp.tool()
async def navigate_to(url: str) -> str:
    """
    Fetch and parse content from a specific URL (Tier 1 API).
    
    Args:
        url: URL to fetch and parse
    
    Returns:
        JSON string with page title, content, and metadata
    """
    result = await web_search.navigate_to(url)
    return json.dumps(result, indent=2)


@mcp.tool()
async def read_file(path: str) -> str:
    """
    Read content from a file (Tier 1 API).
    
    Args:
        path: Path to file (relative or absolute within workspace)
    
    Returns:
        JSON string with file content and metadata
    """
    result = filesystem.read_file(path)
    return json.dumps(result, indent=2)


@mcp.tool()
async def write_file(path: str, content: str) -> str:
    """
    Write content to a file (Tier 1 API).
    
    Args:
        path: Path to file
        content: Content to write
    
    Returns:
        JSON string with success status
    """
    result = filesystem.write_file(path, content)
    return json.dumps(result, indent=2)


@mcp.tool()
async def list_directory(path: str = ".", recursive: bool = False) -> str:
    """
    List files and directories (Tier 1 API).
    
    Args:
        path: Directory path (default: current directory)
        recursive: Whether to list recursively
    
    Returns:
        JSON string with files and directories
    """
    result = filesystem.list_directory(path, recursive)
    return json.dumps(result, indent=2)


@mcp.tool()
async def search_files(query: str, path: str = ".", file_pattern: str = "*") -> str:
    """
    Search for files containing specific text (Tier 1 API).
    
    Args:
        query: Text to search for
        path: Directory to search in (default: current directory)
        file_pattern: File pattern to match (e.g., "*.py")
    
    Returns:
        JSON string with files containing the query
    """
    result = filesystem.search_files(query, path, file_pattern)
    return json.dumps(result, indent=2)


@mcp.tool()
async def execute_code(language: str, code: str) -> str:
    """
    Execute code in a sandboxed environment (Tier 1 API).
    
    Args:
        language: Programming language ('python', 'javascript', or 'shell')
        code: Code to execute
    
    Returns:
        JSON string with stdout, stderr, and exit code
    """
    result = await code_exec.execute_code(language, code)
    return json.dumps(result, indent=2)


@mcp.tool()
async def install_package(language: str, package_name: str) -> str:
    """
    Install a package for the specified language (Tier 1 API).
    
    Args:
        language: Programming language ('python' or 'javascript')
        package_name: Package name to install
    
    Returns:
        JSON string with installation status
    """
    result = code_exec.install_package(language, package_name)
    return json.dumps(result, indent=2)


@mcp.tool()
async def get_recent_github_repos(
    language: str,
    since_hours: int = 24,
    include_readme: bool = False,
    max_results: int = 30
) -> str:
    """
    Get recently updated GitHub repositories with automatic categorization.
    Filters by license (MIT, Apache-2.0, BSD, etc.) and includes categories based on frameworks/tools.
    
    Args:
        language: Programming language (e.g., 'Python', 'JavaScript', 'Go')
        since_hours: Hours back to search (default: 24)
        include_readme: Whether to fetch README content for categorization
        max_results: Maximum results to return (default: 30)
    
    Returns:
        JSON string with recent repos, their metadata, and categories
    """
    repos = await github_service.get_recent_repos_with_categories(
        language=language,
        since_hours=since_hours,
        include_readme=include_readme
    )
    return json.dumps({
        "language": language,
        "since_hours": since_hours,
        "count": len(repos),
        "repos": repos[:max_results]
    }, indent=2)


@mcp.tool()
async def search_arxiv_advanced(
    search_query: Optional[str] = None,
    title: Optional[str] = None,
    author: Optional[str] = None,
    abstract: Optional[str] = None,
    category: Optional[str] = None,
    max_results: int = 10,
    sort_by: str = "relevance"
) -> str:
    """
    Advanced Arxiv search with field-specific queries and proper API integration.
    Follows Arxiv API best practices with rate limiting.
    
    Args:
        search_query: General search query (searches all fields)
        title: Search in paper titles
        author: Search by author name
        abstract: Search in abstracts
        category: Filter by category (e.g., 'cs.AI', 'math.CO')
        max_results: Maximum results (default: 10)
        sort_by: Sort by 'relevance', 'lastUpdatedDate', or 'submittedDate'
    
    Returns:
        JSON string with papers, metadata, and categories
    """
    result = await arxiv_service.search(
        search_query=search_query,
        title=title,
        author=author,
        abstract=abstract,
        category=category,
        max_results=max_results,
        sort_by=sort_by
    )
    return json.dumps(result, indent=2)


@mcp.tool()
async def get_recent_arxiv_papers(
    category: Optional[str] = None,
    days_back: int = 7,
    max_results: int = 20
) -> str:
    """
    Get recently submitted papers from Arxiv.
    
    Args:
        category: Arxiv category (e.g., 'cs.AI', 'cs.LG', 'math.CO')
        days_back: Number of days to look back (default: 7)
        max_results: Maximum results to return (default: 20)
    
    Returns:
        JSON string with recent papers and metadata
    """
    papers = await arxiv_service.search_recent(
        category=category,
        days_back=days_back,
        max_results=max_results
    )
    return json.dumps({
        "category": category,
        "days_back": days_back,
        "count": len(papers),
        "papers": papers
    }, indent=2)


@mcp.resource("data://server-info")
async def get_server_info() -> dict:
    """
    Provides server configuration and status information.

    Resources give LLMs read-only access to data and files.
    Learn more: https://gofastmcp.com/servers/resources
    """
    return {
        "name": "Dataset Scraper MCP Server",
        "version": "4.0.0",
        "features": [
            "github_scraping",
            "github_recent_tracking",
            "github_categorization",
            "arxiv_scraping",
            "arxiv_advanced_search",
            "arxiv_recent_tracking",
            "pdf_parsing",
            "image_parsing",
            "llm_verification",
            "dataset_storage",
            "review_system",
            "tier1_web_search",
            "tier1_filesystem",
            "tier1_code_execution"
        ],
        "tier1_apis": {
            "web_search": ["search_web", "navigate_to"],
            "filesystem": ["read_file", "write_file", "list_directory", "search_files"],
            "code_execution": ["execute_code", "install_package"]
        },
        "enhanced_services": {
            "github": ["get_recent_github_repos"],
            "arxiv": ["search_arxiv_advanced", "get_recent_arxiv_papers"]
        },
        "supported_formats": ["parquet", "jsonl"],
        "supported_languages": ["python", "javascript", "shell", "go", "rust", "typescript"],
        "total_tools": 17,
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
        "service": "dataset-scraper-mcp-server",
        "version": "4.0.0",
        "features": [
            "github_scraping",
            "github_recent_tracking",
            "arxiv_scraping",
            "arxiv_advanced_search",
            "pdf_parsing",
            "image_parsing",
            "llm_verification",
            "dataset_storage",
            "tier1_apis"
        ],
        "total_tools": 17
    })

app = mcp.http_app(path="/mcp")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8001,
        reload=False
    )