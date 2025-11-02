"""
Web scraper modules for various data sources
"""
from .github_scraper import GitHubScraper
from .arxiv_scraper import ArxivScraper

__all__ = ["GitHubScraper", "ArxivScraper"]
