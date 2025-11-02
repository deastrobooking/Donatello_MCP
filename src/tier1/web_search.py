"""
Tier 1 API: Web Search and Navigation
Provides web search and content fetching capabilities for AI assistants
"""
import httpx
from bs4 import BeautifulSoup
from duckduckgo_search import DDGS
from typing import List, Dict, Any
import asyncio


class WebSearchService:
    """Web search and navigation service"""
    
    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=30.0,
            follow_redirects=True,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
        )
    
    async def search_web(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """
        Search the web for a query and return relevant results.
        
        Args:
            query: Search query
            max_results: Maximum number of results to return (1-20)
            
        Returns:
            List of search results with title, url, and snippet
        """
        try:
            max_results = min(max_results, 20)
            
            with DDGS() as ddgs:
                results = []
                for r in ddgs.text(query, max_results=max_results):
                    results.append({
                        "title": r.get("title", ""),
                        "url": r.get("href", ""),
                        "snippet": r.get("body", "")
                    })
                
                return results
        except Exception as e:
            return [{"error": f"Search failed: {str(e)}"}]
    
    async def navigate_to(self, url: str) -> Dict[str, Any]:
        """
        Fetch and parse content from a specific URL.
        
        Args:
            url: URL to fetch
            
        Returns:
            Dict with URL, title, text content, and metadata
        """
        try:
            response = await self.client.get(url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            title = soup.title.string if soup.title else ""
            
            text_content = soup.get_text(separator='\n', strip=True)
            
            text_lines = [line.strip() for line in text_content.split('\n') if line.strip()]
            clean_text = '\n'.join(text_lines)
            
            return {
                "url": url,
                "title": title,
                "content": clean_text[:10000],
                "status_code": response.status_code,
                "content_type": response.headers.get("content-type", ""),
                "full_length": len(clean_text)
            }
        except Exception as e:
            return {"error": f"Failed to fetch URL: {str(e)}"}
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
