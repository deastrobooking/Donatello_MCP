"""
GitHub repositories API endpoints
"""
from fastapi import APIRouter, Query, HTTPException
from typing import Optional
from src.services.github_service import GitHubService

router = APIRouter(prefix="/github", tags=["github"])

# Initialize service
github_service = GitHubService()


@router.get("/recent")
async def get_recent_repos(
    language: str = Query(..., description="Programming language (e.g., Python, JavaScript)"),
    since_hours: int = Query(24, ge=1, le=168, description="Hours back to search"),
    include_readme: bool = Query(False, description="Include README for better categorization"),
    max_results: int = Query(30, ge=1, le=100, description="Maximum results")
):
    """
    Get recently updated GitHub repositories with automatic categorization.
    Filters by open-source licenses and categorizes by framework/tools.
    """
    try:
        repos = await github_service.get_recent_repos_with_categories(
            language=language,
            since_hours=since_hours,
            include_readme=include_readme
        )
        
        return {
            "language": language,
            "since_hours": since_hours,
            "count": len(repos),
            "repos": repos[:max_results]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/categorize")
async def categorize_repo(
    full_name: str = Query(..., description="Repository full name (owner/repo)"),
    include_readme: bool = Query(False, description="Fetch and include README")
):
    """
    Categorize a specific GitHub repository by frameworks and tools used.
    Fetches real repository metadata from GitHub API.
    """
    try:
        owner, repo = full_name.split("/", 1)
        
        # Fetch repository metadata
        repo_data = await github_service.fetch_repository_metadata(owner, repo)
        
        if not repo_data:
            raise HTTPException(status_code=404, detail="Repository not found")
        
        # Optionally fetch README for better categorization
        readme = None
        if include_readme:
            readme = await github_service.fetch_readme(owner, repo)
        
        # Categorize using real metadata
        categories = github_service.categorize_repo(
            language=repo_data.get("language") or "unknown",
            topics=repo_data.get("topics") or [],
            description=repo_data.get("description"),
            readme=readme
        )
        
        return {
            "full_name": full_name,
            "language": repo_data.get("language"),
            "description": repo_data.get("description"),
            "topics": repo_data.get("topics"),
            "categories": categories,
            "stars": repo_data.get("stargazers_count"),
            "forks": repo_data.get("forks_count"),
            "license": repo_data.get("license"),
            "readme_included": include_readme
        }
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid repository name format. Use 'owner/repo'")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
