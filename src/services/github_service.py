"""
Enhanced GitHub service with recent repos tracking, categorization, and license filtering
Based on best practices for GitHub API integration
"""
import asyncio
import datetime as dt
from typing import Any, Dict, List, Optional, Set, Tuple
import os
import httpx
import re

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
GITHUB_API_URL = "https://api.github.com"
DEFAULT_PER_PAGE = int(os.getenv("GITHUB_PER_PAGE", "30"))
MAX_PAGES = int(os.getenv("GITHUB_MAX_PAGES", "2"))
ALLOWED_LICENSES = set(
    (os.getenv("ALLOWED_LICENSES") or "MIT,Apache-2.0,BSD-2-Clause,BSD-3-Clause,CC0-1.0,ISC").split(",")
)

# Framework and category keywords for categorization
FRAMEWORK_KEYWORDS = {
    "python": {
        "web": ["django", "flask", "fastapi", "starlette", "tornado", "quart", "pyramid", "bottle"],
        "ml": ["pytorch", "tensorflow", "scikit-learn", "xgboost", "lightgbm", "transformers", "keras"],
        "data": ["pandas", "numpy", "polars", "duckdb", "sqlalchemy", "pydantic"],
        "devtools": ["pytest", "black", "ruff", "mypy", "poetry", "pdm", "pipenv"],
        "async": ["asyncio", "aiohttp", "trio", "anyio"],
    },
    "javascript": {
        "web": ["react", "vue", "angular", "svelte", "next", "nuxt", "express", "fastify"],
        "tools": ["webpack", "vite", "rollup", "esbuild", "turbopack"],
        "testing": ["jest", "vitest", "cypress", "playwright", "mocha"],
    },
    "typescript": {
        "web": ["react", "vue", "angular", "svelte", "next", "nuxt", "express", "nestjs"],
        "tools": ["webpack", "vite", "rollup", "esbuild"],
        "testing": ["jest", "vitest", "cypress", "playwright"],
    },
    "go": {
        "web": ["gin", "echo", "fiber", "chi", "gorilla"],
        "tools": ["cobra", "viper"],
    },
    "rust": {
        "web": ["actix", "rocket", "axum", "warp"],
        "cli": ["clap", "structopt"],
    },
}


class GitHubRateLimit(Exception):
    """Exception raised when GitHub API rate limit is reached"""
    def __init__(self, reset_epoch: int):
        super().__init__("GitHub rate limit reached")
        self.reset_epoch = reset_epoch


class GitHubService:
    """Enhanced GitHub service for repo tracking and categorization"""
    
    def __init__(self):
        self.base_url = GITHUB_API_URL
        self.token = GITHUB_TOKEN
        self.per_page = DEFAULT_PER_PAGE
        self.max_pages = MAX_PAGES
        self.allowed_licenses = ALLOWED_LICENSES
    
    def _headers(self, etag: Optional[str] = None) -> Dict[str, str]:
        """Generate headers for GitHub API requests"""
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "Donatello-MCP/3.0",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        if etag:
            headers["If-None-Match"] = etag
        return headers
    
    async def _respect_rate_limit(self, resp: httpx.Response):
        """Handle GitHub API rate limiting with backoff"""
        if resp.status_code == 403:
            remaining = resp.headers.get("X-RateLimit-Remaining")
            reset = resp.headers.get("X-RateLimit-Reset")
            if remaining == "0" and reset:
                reset_epoch = int(reset)
                now = int(dt.datetime.now(dt.timezone.utc).timestamp())
                wait = max(0, reset_epoch - now)
                print(f"⏳ Rate limit reached. Waiting {wait} seconds...")
                await asyncio.sleep(wait + 1)
    
    async def search_recent_repos(
        self,
        language: str,
        since: dt.datetime,
        per_page: Optional[int] = None,
        max_pages: Optional[int] = None,
        license_whitelist: Optional[Set[str]] = None,
    ) -> Tuple[List[Dict[str, Any]], Optional[str]]:
        """
        Search for recently updated repositories for a specific language
        
        Args:
            language: Programming language to filter by
            since: DateTime to search from
            per_page: Results per page (default: 30)
            max_pages: Maximum pages to fetch (default: 2)
            license_whitelist: Set of allowed licenses (default: ALLOWED_LICENSES)
        
        Returns:
            Tuple of (list of repo dicts, etag)
        """
        per_page = per_page or self.per_page
        max_pages = max_pages or self.max_pages
        license_whitelist = license_whitelist or self.allowed_licenses
        
        # Format query for GitHub search API
        since_iso = since.replace(microsecond=0).isoformat().replace("+00:00", "Z")
        q = f"language:{language} pushed:>={since_iso}"
        url = f"{self.base_url}/search/repositories"
        
        results: List[Dict[str, Any]] = []
        etag_seen: Optional[str] = None
        
        async with httpx.AsyncClient(timeout=30) as client:
            for page in range(1, max_pages + 1):
                params = {
                    "q": q,
                    "sort": "updated",
                    "order": "desc",
                    "per_page": per_page,
                    "page": page,
                }
                
                resp = await client.get(url, headers=self._headers(), params=params)
                
                # Handle 304 Not Modified
                if resp.status_code == 304:
                    return results, etag_seen
                
                # Handle rate limiting
                if resp.status_code == 403:
                    await self._respect_rate_limit(resp)
                    # Retry once after sleep
                    resp = await client.get(url, headers=self._headers(), params=params)
                
                resp.raise_for_status()
                etag_seen = resp.headers.get("ETag", etag_seen)
                payload = resp.json()
                items = payload.get("items", [])
                
                for item in items:
                    # Filter by license if whitelist provided
                    if license_whitelist:
                        lic = (item.get("license") or {}).get("spdx_id") or ""
                        if lic and lic not in license_whitelist:
                            continue
                    
                    results.append({
                        "id": item["id"],
                        "full_name": item["full_name"],
                        "html_url": item["html_url"],
                        "description": item.get("description"),
                        "topics": item.get("topics", []),
                        "language": item.get("language"),
                        "stargazers_count": item.get("stargazers_count"),
                        "forks_count": item.get("forks_count"),
                        "pushed_at": item.get("pushed_at"),
                        "updated_at": item.get("updated_at"),
                        "created_at": item.get("created_at"),
                        "license": (item.get("license") or {}).get("spdx_id"),
                        "size": item.get("size"),
                        "default_branch": item.get("default_branch"),
                    })
                
                # Stop early if results < per_page (end of results)
                if len(items) < per_page:
                    break
                
                # Be nice to GitHub API - add delay between pages
                if page < max_pages:
                    await asyncio.sleep(1)
        
        return results, etag_seen
    
    async def fetch_repository_metadata(self, owner: str, repo: str) -> Optional[Dict[str, Any]]:
        """
        Fetch repository metadata from GitHub API
        
        Args:
            owner: Repository owner
            repo: Repository name
        
        Returns:
            Repository metadata dict, or None if not found
        """
        url = f"{self.base_url}/repos/{owner}/{repo}"
        
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(url, headers=self._headers())
            
            if resp.status_code == 404:
                return None
            
            if resp.status_code == 403:
                await self._respect_rate_limit(resp)
                resp = await client.get(url, headers=self._headers())
            
            resp.raise_for_status()
            data = resp.json()
            
            return {
                "id": data["id"],
                "full_name": data["full_name"],
                "html_url": data["html_url"],
                "description": data.get("description"),
                "topics": data.get("topics", []),
                "language": data.get("language"),
                "stargazers_count": data.get("stargazers_count"),
                "forks_count": data.get("forks_count"),
                "pushed_at": data.get("pushed_at"),
                "updated_at": data.get("updated_at"),
                "created_at": data.get("created_at"),
                "license": (data.get("license") or {}).get("spdx_id"),
                "size": data.get("size"),
                "default_branch": data.get("default_branch"),
            }
    
    async def fetch_readme(self, owner: str, repo: str) -> Optional[str]:
        """
        Fetch README content for a repository
        
        Args:
            owner: Repository owner
            repo: Repository name
        
        Returns:
            README content as string, or None if not found
        """
        url = f"{self.base_url}/repos/{owner}/{repo}/readme"
        
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(
                url,
                headers={**self._headers(), "Accept": "application/vnd.github.raw"}
            )
            
            if resp.status_code == 404:
                return None
            
            if resp.status_code == 403:
                await self._respect_rate_limit(resp)
                resp = await client.get(
                    url,
                    headers={**self._headers(), "Accept": "application/vnd.github.raw"}
                )
            
            resp.raise_for_status()
            
            # Try to decode as JSON first (metadata response)
            try:
                data = resp.json()
                if "content" in data:
                    import base64
                    return base64.b64decode(data["content"]).decode("utf-8", errors="ignore")
                return resp.text
            except ValueError:
                # Raw text response
                return resp.text
    
    def categorize_repo(
        self,
        language: str,
        topics: List[str],
        description: Optional[str],
        readme: Optional[str] = None,
    ) -> List[str]:
        """
        Categorize a repository based on keywords
        
        Args:
            language: Programming language
            topics: Repository topics
            description: Repository description
            readme: README content (optional)
        
        Returns:
            List of category strings
        """
        text = " ".join(topics + [description or "", readme or ""]).lower()
        categories: List[str] = []
        
        rules = FRAMEWORK_KEYWORDS.get(language.lower(), {})
        for group, keywords in rules.items():
            for keyword in keywords:
                if re.search(rf"\b{re.escape(keyword)}\b", text):
                    if group not in categories:
                        categories.append(group)
                    break
        
        # Fallback categorization
        if not categories:
            if "api" in text:
                categories.append("api")
            elif "cli" in text or "command" in text:
                categories.append("cli")
            elif "library" in text or "package" in text:
                categories.append("library")
        
        return categories
    
    async def get_recent_repos_with_categories(
        self,
        language: str,
        since_hours: int = 24,
        include_readme: bool = False,
    ) -> List[Dict[str, Any]]:
        """
        Get recent repositories with automatic categorization
        
        Args:
            language: Programming language to search
            since_hours: Hours back to search (default: 24)
            include_readme: Whether to fetch README content
        
        Returns:
            List of repository dicts with categories
        """
        since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=since_hours)
        repos, _ = await self.search_recent_repos(language, since)
        
        results: List[Dict[str, Any]] = []
        for repo in repos:
            readme = None
            if include_readme:
                owner, repo_name = repo["full_name"].split("/", 1)
                readme = await self.fetch_readme(owner, repo_name)
                # Be nice to the API
                await asyncio.sleep(0.5)
            
            categories = self.categorize_repo(
                repo.get("language") or language,
                repo.get("topics") or [],
                repo.get("description"),
                readme
            )
            
            repo_out = {**repo, "categories": categories}
            if include_readme:
                repo_out["readme"] = readme
            
            results.append(repo_out)
        
        return results
