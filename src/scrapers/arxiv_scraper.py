"""
Arxiv paper scraper for academic research data
"""
import arxiv
from typing import Dict, List, Optional
from datetime import datetime
import asyncio


class ArxivScraper:
    """Scraper for Arxiv academic papers"""
    
    def __init__(self):
        """Initialize Arxiv scraper"""
        self.client = arxiv.Client()
    
    async def scrape_paper(
        self,
        paper_id: str,
        download_pdf: bool = False,
        pdf_dir: str = "./data/pdfs"
    ) -> Dict:
        """
        Scrape an Arxiv paper by ID
        
        Args:
            paper_id: Arxiv paper ID (e.g., '2301.12345')
            download_pdf: Whether to download the PDF
            pdf_dir: Directory to save PDFs
            
        Returns:
            Dictionary containing paper data
        """
        try:
            search = arxiv.Search(id_list=[paper_id])
            paper = next(self.client.results(search))
            
            data = {
                "id": f"arxiv-{paper_id}",
                "source": "arxiv",
                "arxiv_id": paper.entry_id,
                "title": paper.title,
                "abstract": paper.summary,
                "authors": [author.name for author in paper.authors],
                "published": paper.published.isoformat(),
                "updated": paper.updated.isoformat(),
                "categories": paper.categories,
                "primary_category": paper.primary_category,
                "pdf_url": paper.pdf_url,
                "scraped_at": datetime.utcnow().isoformat(),
                "pdf_path": None
            }
            
            # Download PDF if requested
            if download_pdf:
                import os
                os.makedirs(pdf_dir, exist_ok=True)
                pdf_path = f"{pdf_dir}/{paper_id.replace('/', '-')}.pdf"
                paper.download_pdf(filename=pdf_path)
                data["pdf_path"] = pdf_path
            
            return data
            
        except Exception as e:
            raise Exception(f"Error scraping Arxiv paper {paper_id}: {str(e)}")
    
    async def search_papers(
        self,
        query: str,
        max_results: int = 10,
        sort_by: arxiv.SortCriterion = arxiv.SortCriterion.Relevance,
        category: Optional[str] = None
    ) -> List[Dict]:
        """
        Search for papers on Arxiv
        
        Args:
            query: Search query
            max_results: Maximum number of results
            sort_by: Sort criterion (Relevance, LastUpdatedDate, SubmittedDate)
            category: Filter by category (e.g., 'cs.AI', 'math.CO')
            
        Returns:
            List of paper data dictionaries
        """
        try:
            search_query = query
            if category:
                search_query = f"cat:{category} AND {query}"
            
            search = arxiv.Search(
                query=search_query,
                max_results=max_results,
                sort_by=sort_by
            )
            
            papers = []
            for paper in self.client.results(search):
                papers.append({
                    "id": f"arxiv-{paper.entry_id.split('/')[-1]}",
                    "source": "arxiv",
                    "arxiv_id": paper.entry_id,
                    "title": paper.title,
                    "abstract": paper.summary,
                    "authors": [author.name for author in paper.authors],
                    "published": paper.published.isoformat(),
                    "updated": paper.updated.isoformat(),
                    "categories": paper.categories,
                    "primary_category": paper.primary_category,
                    "pdf_url": paper.pdf_url
                })
            
            return papers
            
        except Exception as e:
            raise Exception(f"Error searching Arxiv: {str(e)}")
