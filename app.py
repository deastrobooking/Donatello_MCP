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
import json

from src.processors.pipeline import DataPipeline
from src.storage.dataset_storage import DatasetStorage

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


@mcp.resource("data://server-info")
async def get_server_info() -> dict:
    """
    Provides server configuration and status information.

    Resources give LLMs read-only access to data and files.
    Learn more: https://gofastmcp.com/servers/resources
    """
    return {
        "name": "Dataset Scraper MCP Server",
        "version": "2.0.0",
        "features": [
            "github_scraping",
            "arxiv_scraping",
            "pdf_parsing",
            "image_parsing",
            "llm_verification",
            "dataset_storage",
            "review_system"
        ],
        "supported_formats": ["parquet", "jsonl"],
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
        "version": "2.0.0",
        "features": [
            "github_scraping",
            "arxiv_scraping",
            "pdf_parsing",
            "image_parsing",
            "llm_verification",
            "dataset_storage"
        ]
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

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8001,
        reload=False
    )