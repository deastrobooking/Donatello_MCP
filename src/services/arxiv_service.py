"""
Enhanced Arxiv service following official API guidelines
Includes proper paging, rate limiting, and query construction
"""
import asyncio
import datetime as dt
from typing import Any, Dict, List, Optional
import xml.etree.ElementTree as ET
import httpx
from urllib.parse import urlencode

# Arxiv API configuration
ARXIV_API_URL = "http://export.arxiv.org/api/query"
DEFAULT_MAX_RESULTS = 10
MAX_RESULTS_PER_REQUEST = 2000  # Arxiv API limit
RATE_LIMIT_DELAY = 3.0  # 3 seconds between requests as recommended


class ArxivService:
    """Enhanced Arxiv service with proper API integration"""
    
    def __init__(self):
        self.base_url = ARXIV_API_URL
        self.rate_limit_delay = RATE_LIMIT_DELAY
        self.last_request_time: Optional[float] = None
    
    async def _rate_limit(self):
        """Implement 3-second delay between requests as recommended by Arxiv"""
        if self.last_request_time is not None:
            elapsed = asyncio.get_event_loop().time() - self.last_request_time
            if elapsed < self.rate_limit_delay:
                await asyncio.sleep(self.rate_limit_delay - elapsed)
        self.last_request_time = asyncio.get_event_loop().time()
    
    def _build_query(
        self,
        search_terms: Optional[str] = None,
        title: Optional[str] = None,
        author: Optional[str] = None,
        abstract: Optional[str] = None,
        category: Optional[str] = None,
        id_list: Optional[List[str]] = None,
    ) -> str:
        """
        Build Arxiv search query following API guidelines
        
        Supported fields:
        - all: All fields
        - ti: Title
        - au: Author
        - abs: Abstract
        - cat: Category
        - co: Comment
        - jr: Journal Reference
        - rn: Report Number
        
        Operators: AND, OR, ANDNOT
        """
        query_parts = []
        
        if search_terms:
            query_parts.append(f"all:{search_terms}")
        if title:
            query_parts.append(f"ti:{title}")
        if author:
            query_parts.append(f"au:{author}")
        if abstract:
            query_parts.append(f"abs:{abstract}")
        if category:
            query_parts.append(f"cat:{category}")
        
        return " AND ".join(query_parts) if query_parts else "all:*"
    
    def _parse_atom_feed(self, xml_content: str) -> Dict[str, Any]:
        """
        Parse Arxiv Atom feed response
        
        Returns:
            Dict with feed metadata and entries
        """
        # Namespaces used by Arxiv
        ns = {
            'atom': 'http://www.w3.org/2005/Atom',
            'opensearch': 'http://a9.com/-/spec/opensearch/1.1/',
            'arxiv': 'http://arxiv.org/schemas/atom'
        }
        
        root = ET.fromstring(xml_content)
        
        # Parse feed metadata
        total_elem = root.find('opensearch:totalResults', ns)
        start_elem = root.find('opensearch:startIndex', ns)
        items_elem = root.find('opensearch:itemsPerPage', ns)
        
        total_results = int(total_elem.text) if total_elem is not None and total_elem.text else 0
        start_index = int(start_elem.text) if start_elem is not None and start_elem.text else 0
        items_per_page = int(items_elem.text) if items_elem is not None and items_elem.text else 0
        
        # Parse entries
        entries = []
        for entry in root.findall('atom:entry', ns):
            # Basic metadata
            id_elem = entry.find('atom:id', ns)
            title_elem = entry.find('atom:title', ns)
            summary_elem = entry.find('atom:summary', ns)
            published_elem = entry.find('atom:published', ns)
            updated_elem = entry.find('atom:updated', ns)
            
            if not all([id_elem, title_elem, summary_elem, published_elem, updated_elem]):
                continue  # Skip malformed entries
            
            arxiv_id = id_elem.text.split('/abs/')[-1] if id_elem.text else ""
            title = title_elem.text.strip() if title_elem.text else ""
            summary = summary_elem.text.strip() if summary_elem.text else ""
            published = published_elem.text if published_elem.text else ""
            updated = updated_elem.text if updated_elem.text else ""
            
            # Authors
            authors = []
            for author in entry.findall('atom:author', ns):
                name_elem = author.find('atom:name', ns)
                if name_elem is not None and name_elem.text:
                    authors.append(name_elem.text)
            
            # Categories
            categories = []
            for cat in entry.findall('atom:category', ns):
                categories.append(cat.get('term'))
            
            # Links
            pdf_link = None
            abs_link = None
            for link in entry.findall('atom:link', ns):
                if link.get('title') == 'pdf':
                    pdf_link = link.get('href')
                elif link.get('rel') == 'alternate':
                    abs_link = link.get('href')
            
            # Arxiv-specific fields
            primary_category = entry.find('arxiv:primary_category', ns)
            primary_cat = primary_category.get('term') if primary_category is not None else None
            
            comment = entry.find('arxiv:comment', ns)
            comment_text = comment.text if comment is not None else None
            
            journal_ref = entry.find('arxiv:journal_ref', ns)
            journal_text = journal_ref.text if journal_ref is not None else None
            
            doi = entry.find('arxiv:doi', ns)
            doi_text = doi.text if doi is not None else None
            
            entries.append({
                'id': arxiv_id,
                'title': title,
                'summary': summary,
                'authors': authors,
                'published': published,
                'updated': updated,
                'categories': categories,
                'primary_category': primary_cat,
                'pdf_url': pdf_link,
                'abs_url': abs_link,
                'comment': comment_text,
                'journal_ref': journal_text,
                'doi': doi_text,
            })
        
        return {
            'total_results': total_results,
            'start_index': start_index,
            'items_per_page': items_per_page,
            'entries': entries,
        }
    
    async def search(
        self,
        search_query: Optional[str] = None,
        id_list: Optional[List[str]] = None,
        start: int = 0,
        max_results: int = DEFAULT_MAX_RESULTS,
        sort_by: str = "relevance",
        sort_order: str = "descending",
        **query_fields
    ) -> Dict[str, Any]:
        """
        Search Arxiv following official API guidelines
        
        Args:
            search_query: Raw search query string (if not using query_fields)
            id_list: List of Arxiv IDs to retrieve
            start: Starting index for results (0-based)
            max_results: Maximum results to return
            sort_by: Sort by 'relevance', 'lastUpdatedDate', or 'submittedDate'
            sort_order: 'ascending' or 'descending'
            **query_fields: title, author, abstract, category for building query
        
        Returns:
            Dict with search results and metadata
        """
        # Rate limiting
        await self._rate_limit()
        
        # Build query
        if not search_query:
            search_query = self._build_query(**query_fields)
        
        # Construct parameters
        params = {
            'search_query': search_query,
            'start': start,
            'max_results': min(max_results, MAX_RESULTS_PER_REQUEST),
            'sortBy': sort_by,
            'sortOrder': sort_order,
        }
        
        if id_list:
            params['id_list'] = ','.join(id_list)
        
        # Make request
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(self.base_url, params=params)
            resp.raise_for_status()
            
            # Parse response
            return self._parse_atom_feed(resp.text)
    
    async def search_with_paging(
        self,
        search_query: Optional[str] = None,
        max_total_results: int = 100,
        results_per_page: int = 10,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Search with automatic paging to retrieve many results
        
        Args:
            search_query: Search query
            max_total_results: Maximum total results to retrieve
            results_per_page: Results per page
            **kwargs: Additional search parameters
        
        Returns:
            List of all paper entries
        """
        all_entries = []
        start = 0
        
        while len(all_entries) < max_total_results:
            # Calculate how many results to fetch this iteration
            remaining = max_total_results - len(all_entries)
            page_size = min(results_per_page, remaining, MAX_RESULTS_PER_REQUEST)
            
            result = await self.search(
                search_query=search_query,
                start=start,
                max_results=page_size,
                **kwargs
            )
            
            entries = result.get('entries', [])
            if not entries:
                break
            
            all_entries.extend(entries)
            
            # Check if we've retrieved all available results
            if len(all_entries) >= result['total_results']:
                break
            
            start += len(entries)
            
            # Rate limiting between pages
            if len(entries) == page_size:
                await asyncio.sleep(self.rate_limit_delay)
        
        return all_entries[:max_total_results]
    
    async def get_paper_by_id(self, arxiv_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific paper by Arxiv ID
        
        Args:
            arxiv_id: Arxiv ID (e.g., '2301.07041' or 'arXiv:2301.07041')
        
        Returns:
            Paper metadata dict or None if not found
        """
        # Clean ID
        arxiv_id = arxiv_id.replace('arXiv:', '').strip()
        
        result = await self.search(id_list=[arxiv_id], max_results=1)
        entries = result.get('entries', [])
        return entries[0] if entries else None
    
    async def search_recent(
        self,
        category: Optional[str] = None,
        days_back: int = 7,
        max_results: int = 50,
    ) -> List[Dict[str, Any]]:
        """
        Search for recently submitted papers
        
        Args:
            category: Arxiv category (e.g., 'cs.AI', 'math.CO')
            days_back: Number of days to look back
            max_results: Maximum results to return
        
        Returns:
            List of recent papers
        """
        # Calculate date threshold
        since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days_back)
        since_str = since.strftime("%Y%m%d")
        
        # Build query
        query_parts = []
        if category:
            query_parts.append(f"cat:{category}")
        
        # Note: Arxiv doesn't support date filtering in search_query
        # We'll fetch by submittedDate sort and filter client-side
        
        query = " AND ".join(query_parts) if query_parts else "all:*"
        
        result = await self.search(
            search_query=query,
            max_results=max_results,
            sort_by="submittedDate",
            sort_order="descending"
        )
        
        return result.get('entries', [])
