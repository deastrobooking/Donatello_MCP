"""
Complete data processing pipeline
"""
from typing import Dict, List, Optional
import asyncio
import json
from ..scrapers.github_scraper import GitHubScraper
from ..scrapers.arxiv_scraper import ArxivScraper
from ..parsers.pdf_parser import PDFParser
from ..parsers.image_parser import ImageParser
from ..llm.data_processor import LLMDataProcessor
from ..storage.dataset_storage import DatasetStorage


class DataPipeline:
    """Complete pipeline for scraping, parsing, processing, and storing datasets"""
    
    def __init__(self, data_dir: str = "./data"):
        """
        Initialize data pipeline
        
        Args:
            data_dir: Base directory for data storage
        """
        self.github_scraper = GitHubScraper()
        self.arxiv_scraper = ArxivScraper()
        self.pdf_parser = PDFParser()
        self.image_parser = ImageParser()
        self.llm_processor = LLMDataProcessor()
        self.storage = DatasetStorage(data_dir)
    
    async def process_github_repo(
        self,
        repo_name: str,
        verify_with_llm: bool = True,
        save_for_review: bool = True
    ) -> Dict:
        """
        Process a GitHub repository through the full pipeline
        
        Args:
            repo_name: Repository name (owner/repo)
            verify_with_llm: Whether to verify data with LLM
            save_for_review: Whether to save for human review
            
        Returns:
            Processing result with paths and stats
        """
        try:
            # Scrape repository
            repo_data = await self.github_scraper.scrape_repository(repo_name)
            
            # Process each file
            processed_items = []
            for file_data in repo_data.get("files", []):
                item = {
                    "id": f"{repo_data['id']}-{file_data['path']}",
                    "source": "github",
                    "repo": repo_name,
                    "file_path": file_data["path"],
                    "code": file_data["content"],
                    "language": repo_data.get("language") or "unknown",
                    "license": repo_data.get("license") or "unknown"
                }
                
                # Verify with LLM if requested
                if verify_with_llm:
                    try:
                        verification = await self.llm_processor.verify_data(item)
                        item["verification_json"] = json.dumps(verification)
                        item["verified"] = verification.get("verified", False)
                        item["quality_score"] = verification.get("quality_score", 0.0)
                    except Exception as e:
                        # Handle verification errors gracefully
                        print(f"Verification failed: {e}")
                        item["verification_json"] = json.dumps({
                            "verified": False,
                            "error": str(e),
                            "quality_score": 0.0,
                            "note": "Verification failed due to error"
                        })
                        item["verified"] = False
                        item["quality_score"] = 0.0
                    
                    # Always include all items
                    processed_items.append(item)
                else:
                    # Default values when verification is skipped
                    item["verification_json"] = json.dumps({"verified": True, "note": "No verification requested"})
                    item["verified"] = True
                    item["quality_score"] = 1.0
                    processed_items.append(item)
            
            # Save for review or directly to storage
            if save_for_review:
                review_path = self.storage.save_for_review(
                    processed_items,
                    f"github_{repo_name.replace('/', '_')}",
                    metadata={
                        "source": "github",
                        "repo_name": repo_name,
                        "total_files": len(processed_items)
                    }
                )
                return {
                    "status": "saved_for_review",
                    "review_path": review_path,
                    "items_processed": len(processed_items)
                }
            else:
                paths = self.storage.save_both_formats(
                    processed_items,
                    f"github_{repo_name.replace('/', '_')}"
                )
                return {
                    "status": "saved",
                    "paths": paths,
                    "items_processed": len(processed_items)
                }
                
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def process_arxiv_papers(
        self,
        query: str,
        max_results: int = 10,
        download_pdfs: bool = True,
        verify_with_llm: bool = True,
        save_for_review: bool = True
    ) -> Dict:
        """
        Process Arxiv papers through the full pipeline
        
        Args:
            query: Search query
            max_results: Maximum number of papers
            download_pdfs: Whether to download PDFs
            verify_with_llm: Whether to verify data with LLM
            save_for_review: Whether to save for human review
            
        Returns:
            Processing result with paths and stats
        """
        try:
            # Search papers
            papers = await self.arxiv_scraper.search_papers(query, max_results)
            
            processed_items = []
            for paper in papers:
                item = {
                    "id": paper["id"],
                    "source": paper["source"],
                    "arxiv_id": paper["arxiv_id"],
                    "title": paper["title"],
                    "abstract": paper["abstract"],
                    "authors_json": json.dumps(paper["authors"]),
                    "published": paper["published"],
                    "updated": paper.get("updated", paper["published"]),
                    "categories_json": json.dumps(paper["categories"]),
                    "primary_category": paper["primary_category"],
                    "pdf_url": paper["pdf_url"]
                }
                
                # Download and parse PDF if requested
                if download_pdfs and "arxiv_id" in paper:
                    paper_id = paper["arxiv_id"].split("/")[-1]
                    try:
                        pdf_data = await self.arxiv_scraper.scrape_paper(
                            paper_id,
                            download_pdf=True
                        )
                        
                        if pdf_data.get("pdf_path"):
                            # Parse PDF (returns flattened structure)
                            parsed = self.pdf_parser.extract_structured_data(
                                pdf_data["pdf_path"]
                            )
                            # Merge ALL parsed data into item (no data loss)
                            item["full_text"] = parsed.get("full_text", "")
                            item["sections_json"] = parsed.get("sections_json", "[]")
                            item["tables_json"] = parsed.get("tables_json", "[]")
                            item["has_tables"] = parsed.get("has_tables", False)
                            item["num_pages"] = parsed.get("num_pages", 0)
                            item["metadata_json"] = parsed.get("metadata_json", "{}")
                            item["pdf_file_path"] = parsed.get("file_path", "")
                    except Exception as e:
                        print(f"Could not process PDF for {paper_id}: {e}")
                        item["full_text"] = ""
                        item["sections_json"] = "[]"
                        item["tables_json"] = "[]"
                        item["has_tables"] = False
                        item["num_pages"] = 0
                        item["metadata_json"] = "{}"
                        item["pdf_file_path"] = ""
                
                # Verify with LLM if requested
                if verify_with_llm:
                    try:
                        verification = await self.llm_processor.verify_data(item)
                        item["verification_json"] = json.dumps(verification)
                        item["verified"] = verification.get("verified", False)
                        item["quality_score"] = verification.get("quality_score", 0.0)
                    except Exception as e:
                        # Handle verification errors gracefully
                        print(f"Verification failed for Arxiv item: {e}")
                        item["verification_json"] = json.dumps({
                            "verified": False,
                            "error": str(e),
                            "quality_score": 0.0,
                            "note": "Verification failed due to error"
                        })
                        item["verified"] = False
                        item["quality_score"] = 0.0
                    
                    processed_items.append(item)
                else:
                    item["verification_json"] = json.dumps({"verified": True, "note": "No verification requested"})
                    item["verified"] = True
                    item["quality_score"] = 1.0
                    processed_items.append(item)
            
            # Save for review or directly to storage
            dataset_name = f"arxiv_{query.replace(' ', '_')[:30]}"
            
            if save_for_review:
                review_path = self.storage.save_for_review(
                    processed_items,
                    dataset_name,
                    metadata={
                        "source": "arxiv",
                        "query": query,
                        "total_papers": len(processed_items)
                    }
                )
                return {
                    "status": "saved_for_review",
                    "review_path": review_path,
                    "items_processed": len(processed_items)
                }
            else:
                paths = self.storage.save_both_formats(processed_items, dataset_name)
                return {
                    "status": "saved",
                    "paths": paths,
                    "items_processed": len(processed_items)
                }
                
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def process_custom_files(
        self,
        file_paths: List[str],
        dataset_name: str,
        verify_with_llm: bool = True,
        save_for_review: bool = True
    ) -> Dict:
        """
        Process custom PDF/image files through the pipeline
        
        Args:
            file_paths: List of file paths to process
            dataset_name: Name for the dataset
            verify_with_llm: Whether to verify data with LLM
            save_for_review: Whether to save for human review
            
        Returns:
            Processing result with paths and stats
        """
        try:
            processed_items = []
            
            for file_path in file_paths:
                # Determine file type and parse (returns flattened structure)
                if file_path.lower().endswith('.pdf'):
                    parsed = self.pdf_parser.parse_pdf(file_path)
                elif file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
                    parsed = self.image_parser.parse_image(file_path)
                else:
                    print(f"Unsupported file type: {file_path}")
                    continue
                
                # Verify with LLM if requested
                if verify_with_llm:
                    try:
                        verification = await self.llm_processor.verify_data(parsed)
                        parsed["verification_json"] = json.dumps(verification)
                        parsed["verified"] = verification.get("verified", False)
                        parsed["quality_score"] = verification.get("quality_score", 0.0)
                    except Exception as e:
                        # Handle verification errors gracefully
                        print(f"Verification failed for custom file: {e}")
                        parsed["verification_json"] = json.dumps({
                            "verified": False,
                            "error": str(e),
                            "quality_score": 0.0,
                            "note": "Verification failed due to error"
                        })
                        parsed["verified"] = False
                        parsed["quality_score"] = 0.0
                    
                    processed_items.append(parsed)
                else:
                    parsed["verification_json"] = json.dumps({"verified": True, "note": "No verification requested"})
                    parsed["verified"] = True
                    parsed["quality_score"] = 1.0
                    processed_items.append(parsed)
            
            # Save for review or directly to storage
            if save_for_review:
                review_path = self.storage.save_for_review(
                    processed_items,
                    dataset_name,
                    metadata={
                        "source": "custom",
                        "total_files": len(processed_items)
                    }
                )
                return {
                    "status": "saved_for_review",
                    "review_path": review_path,
                    "items_processed": len(processed_items)
                }
            else:
                paths = self.storage.save_both_formats(processed_items, dataset_name)
                return {
                    "status": "saved",
                    "paths": paths,
                    "items_processed": len(processed_items)
                }
                
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
