"""
GitHub repository scraper for code and documentation
"""
import os
import json
from typing import Dict, List, Optional
from github import Github
from datetime import datetime
import asyncio


class GitHubScraper:
    """Scraper for GitHub repositories"""
    
    def __init__(self, access_token: Optional[str] = None):
        """
        Initialize GitHub scraper
        
        Args:
            access_token: GitHub personal access token (optional, from env if not provided)
        """
        token = access_token or os.getenv("GITHUB_TOKEN")
        self.github = Github(token) if token else Github()
        
    async def scrape_repository(
        self,
        repo_name: str,
        include_code: bool = True,
        include_readme: bool = True,
        include_issues: bool = False,
        max_files: int = 100
    ) -> Dict:
        """
        Scrape a GitHub repository
        
        Args:
            repo_name: Repository name in format 'owner/repo'
            include_code: Include source code files
            include_readme: Include README content
            include_issues: Include issues and discussions
            max_files: Maximum number of files to scrape
            
        Returns:
            Dictionary containing scraped data
        """
        try:
            repo = self.github.get_repo(repo_name)
            
            data = {
                "id": f"github-{repo_name.replace('/', '-')}",
                "source": "github",
                "repo_name": repo_name,
                "description": repo.description,
                "language": repo.language,
                "stars": repo.stargazers_count,
                "forks": repo.forks_count,
                "created_at": repo.created_at.isoformat(),
                "updated_at": repo.updated_at.isoformat(),
                "license": repo.license.name if repo.license else None,
                "scraped_at": datetime.utcnow().isoformat(),
                "files": [],
                "readme": None,
                "issues": []
            }
            
            # Get README
            if include_readme:
                try:
                    readme = repo.get_readme()
                    data["readme"] = {
                        "content": readme.decoded_content.decode('utf-8'),
                        "path": readme.path
                    }
                except Exception as e:
                    print(f"Could not fetch README: {e}")
            
            # Get code files
            if include_code:
                contents = repo.get_contents("")
                file_count = 0
                
                while contents and file_count < max_files:
                    file_content = contents.pop(0)
                    
                    if file_content.type == "dir":
                        try:
                            contents.extend(repo.get_contents(file_content.path))
                        except:
                            continue
                    else:
                        # Only include common code files
                        extensions = ['.py', '.js', '.java', '.cpp', '.c', '.go', '.rs', '.ts', '.jsx', '.tsx']
                        if any(file_content.path.endswith(ext) for ext in extensions):
                            try:
                                content = file_content.decoded_content.decode('utf-8')
                                data["files"].append({
                                    "path": file_content.path,
                                    "content": content,
                                    "size": file_content.size,
                                    "sha": file_content.sha
                                })
                                file_count += 1
                            except:
                                continue
            
            # Get issues (optional)
            if include_issues:
                for issue in repo.get_issues(state='all')[:20]:  # Limit to 20 issues
                    data["issues"].append({
                        "number": issue.number,
                        "title": issue.title,
                        "body": issue.body,
                        "state": issue.state,
                        "created_at": issue.created_at.isoformat()
                    })
            
            return data
            
        except Exception as e:
            raise Exception(f"Error scraping GitHub repository {repo_name}: {str(e)}")
    
    async def search_repositories(
        self,
        query: str,
        language: Optional[str] = None,
        max_results: int = 10
    ) -> List[str]:
        """
        Search for repositories
        
        Args:
            query: Search query
            language: Filter by programming language
            max_results: Maximum number of results
            
        Returns:
            List of repository full names
        """
        search_query = query
        if language:
            search_query += f" language:{language}"
        
        repositories = self.github.search_repositories(search_query)
        return [repo.full_name for repo in repositories[:max_results]]
