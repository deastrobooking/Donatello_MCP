# Enhanced GitHub and Arxiv Services

## Overview

Donatello MCP v4.0.0 includes enhanced GitHub and Arxiv services following industry best practices and official API guidelines. These services provide advanced repository tracking, categorization, and academic paper search capabilities.

## Enhanced GitHub Service

### Features

- **Recent Repository Tracking**: Monitor newly updated repositories for any programming language
- **Automatic Categorization**: Classify repos by framework, tools, and purpose
- **License Filtering**: Only returns open-source licensed projects (MIT, Apache-2.0, BSD, ISC, etc.)
- **Rate Limiting**: Respectful API usage with automatic backoff
- **README Analysis**: Optional README fetching for better categorization

### Programming Languages Supported

- Python (django, flask, fastapi, pytorch, tensorflow, pandas, pytest, etc.)
- JavaScript/TypeScript (react, vue, angular, express, next, jest, etc.)
- Go (gin, echo, fiber, cobra, etc.)
- Rust (actix, rocket, axum, clap, etc.)

### Category Types

- **web**: Web frameworks and servers
- **ml**: Machine learning libraries
- **data**: Data processing and analysis
- **devtools**: Development tools and testing
- **async**: Async/await frameworks
- **cli**: Command-line tools
- **api**: API libraries
- **library**: General-purpose libraries

### MCP Tool

```typescript
get_recent_github_repos(
    language: str,           // e.g., "Python", "JavaScript"
    since_hours: int = 24,   // Hours back to search
    include_readme: bool = false,  // Fetch READMEs for better categorization
    max_results: int = 30    // Maximum repos to return
)
```

**Returns:**
```json
{
  "language": "Python",
  "since_hours": 24,
  "count": 15,
  "repos": [
    {
      "id": 123456,
      "full_name": "owner/repo",
      "html_url": "https://github.com/owner/repo",
      "description": "A great Python library",
      "topics": ["python", "fastapi", "async"],
      "language": "Python",
      "stargazers_count": 1500,
      "forks_count": 200,
      "pushed_at": "2025-11-02T05:00:00Z",
      "updated_at": "2025-11-02T05:15:00Z",
      "license": "MIT",
      "categories": ["web", "async"],
      "readme": "# Project Title..."  // If include_readme=true
    }
  ]
}
```

### Backend API Endpoints

#### GET /api/v1/github/recent

Get recently updated repositories with automatic categorization.

**Parameters:**
- `language` (required): Programming language
- `since_hours` (default: 24): Hours back to search (1-168)
- `include_readme` (default: false): Include README for better categorization
- `max_results` (default: 30): Maximum results (1-100)

**Example:**
```bash
curl "http://localhost:8080/api/v1/github/recent?language=Python&since_hours=48&max_results=10"
```

#### GET /api/v1/github/categorize

Categorize a specific GitHub repository.

**Parameters:**
- `full_name` (required): Repository full name (owner/repo)
- `include_readme` (default: false): Fetch and include README

**Example:**
```bash
curl "http://localhost:8080/api/v1/github/categorize?full_name=python/cpython&include_readme=true"
```

---

## Enhanced Arxiv Service

### Features

- **Field-Specific Search**: Search by title, author, abstract, or category
- **Advanced Paging**: Automatic pagination with rate limiting
- **Sort Options**: By relevance, last updated, or submission date
- **Recent Papers**: Get papers from the last N days
- **Official API Compliance**: Follows Arxiv API best practices
- **3-Second Rate Limiting**: As recommended by Arxiv

### Supported Fields

- `all`: All fields (default)
- `ti`: Title
- `au`: Author
- `abs`: Abstract
- `cat`: Category (e.g., cs.AI, math.CO)
- `co`: Comment
- `jr`: Journal Reference
- `rn`: Report Number

### Popular Categories

- **Computer Science**: cs.AI, cs.LG, cs.CL, cs.CV, cs.CR, cs.DB, cs.DC, cs.DS
- **Mathematics**: math.CO, math.AG, math.NT, math.PR, math.ST
- **Physics**: physics.comp-ph, quant-ph, astro-ph, hep-th
- **Quantitative Finance**: q-fin.GN, q-fin.ST, q-fin.TR

### MCP Tools

#### search_arxiv_advanced()

Advanced search with field-specific queries.

```typescript
search_arxiv_advanced(
    search_query?: str,      // General search (all fields)
    title?: str,             // Search in titles
    author?: str,            // Search by author
    abstract?: str,          // Search in abstracts
    category?: str,          // Filter by category
    max_results: int = 10,   // Maximum results
    sort_by: str = "relevance"  // relevance, lastUpdatedDate, submittedDate
)
```

**Example:**
```json
{
  "title": "neural networks",
  "category": "cs.LG",
  "max_results": 5
}
```

#### get_recent_arxiv_papers()

Get recently submitted papers.

```typescript
get_recent_arxiv_papers(
    category?: str,          // e.g., "cs.AI"
    days_back: int = 7,      // Days to look back
    max_results: int = 20    // Maximum results
)
```

### Backend API Endpoints

#### GET /api/v1/arxiv/search

Advanced Arxiv search with field-specific queries.

**Parameters:**
- `search_query` (optional): General search query
- `title` (optional): Search in titles
- `author` (optional): Search by author
- `abstract` (optional): Search in abstracts
- `category` (optional): Filter by category
- `max_results` (default: 10): Maximum results (1-100)
- `sort_by` (default: "relevance"): Sort option

**Example:**
```bash
curl "http://localhost:8080/api/v1/arxiv/search?title=transformer&category=cs.LG&max_results=5"
```

**Response:**
```json
{
  "total_results": 150,
  "start_index": 0,
  "items_per_page": 5,
  "entries": [
    {
      "id": "2301.07041",
      "title": "Attention Is All You Need",
      "summary": "The dominant sequence transduction models...",
      "authors": ["Ashish Vaswani", "Noam Shazeer"],
      "published": "2017-06-12T17:57:34Z",
      "updated": "2017-12-06T19:40:08Z",
      "categories": ["cs.CL", "cs.LG"],
      "primary_category": "cs.CL",
      "pdf_url": "http://arxiv.org/pdf/2301.07041v1",
      "abs_url": "http://arxiv.org/abs/2301.07041v1",
      "comment": "15 pages, 5 figures",
      "journal_ref": "NeurIPS 2017",
      "doi": "10.48550/arXiv.2301.07041"
    }
  ]
}
```

#### GET /api/v1/arxiv/recent

Get recently submitted papers.

**Parameters:**
- `category` (optional): Arxiv category
- `days_back` (default: 7): Days to look back (1-30)
- `max_results` (default: 20): Maximum results (1-100)

**Example:**
```bash
curl "http://localhost:8080/api/v1/arxiv/recent?category=cs.AI&days_back=3&max_results=10"
```

#### GET /api/v1/arxiv/paper/{arxiv_id}

Get a specific paper by Arxiv ID.

**Example:**
```bash
curl "http://localhost:8080/api/v1/arxiv/paper/2301.07041"
```

---

## Rate Limiting & Best Practices

### GitHub Service

- **Rate Limit**: 5,000 requests/hour (authenticated)
- **Backoff Strategy**: Automatic sleep when rate limit reached
- **Delay Between Pages**: 1 second
- **Conditional Requests**: ETag support for efficient polling

### Arxiv Service

- **Rate Limit**: 3 seconds between requests (recommended)
- **Max Results Per Request**: 2,000 (API limit)
- **Max Total Results**: 30,000 (API limit)
- **Automatic Paging**: Handles pagination automatically

---

## Use Cases

### GitHub Service

1. **Monitor New Projects**: Track recently updated repos in your favorite language
2. **Discover Frameworks**: Find repos categorized by framework/tools
3. **License Compliance**: Filter by open-source licenses
4. **Dataset Creation**: Collect training data from recent code

**Example Workflow:**
```python
# Get recent Python web frameworks
repos = await get_recent_github_repos(
    language="Python",
    since_hours=24,
    include_readme=True
)

# Filter by category
web_frameworks = [r for r in repos if "web" in r["categories"]]

# Create dataset
for repo in web_frameworks:
    dataset = await scrape_github_repository(
        repo_name=repo["full_name"],
        verify_with_llm=True
    )
```

### Arxiv Service

1. **Research Monitoring**: Track new papers in your field
2. **Literature Review**: Search by topic and author
3. **Dataset Creation**: Collect papers for training
4. **Citation Analysis**: Get paper metadata and references

**Example Workflow:**
```python
# Find recent AI papers
papers = await get_recent_arxiv_papers(
    category="cs.AI",
    days_back=7,
    max_results=50
)

# Search for specific author's work
author_papers = await search_arxiv_advanced(
    author="Yoshua Bengio",
    category="cs.LG",
    max_results=20
)

# Create dataset from papers
for paper in papers:
    dataset = await search_arxiv_papers(
        query=f"id:{paper['id']}",
        download_pdfs=True,
        verify_with_llm=True
    )
```

---

## Technical Implementation

### GitHub Service (`src/services/github_service.py`)

- **Async HTTP Client**: httpx for efficient API calls
- **Error Handling**: Comprehensive exception handling
- **Regex Categorization**: Pattern matching for frameworks/tools
- **License Whitelisting**: Configurable allowed licenses

### Arxiv Service (`src/services/arxiv_service.py`)

- **XML Parsing**: ET (ElementTree) for Atom feed parsing
- **Query Builder**: Construct complex search queries
- **Namespace Handling**: Proper XML namespace support
- **Rate Limiting**: Asyncio-based delay enforcement

---

## Configuration

### Environment Variables

```bash
# GitHub Service
GITHUB_TOKEN=your_github_token  # Optional but recommended for higher rate limits
GITHUB_PER_PAGE=30              # Results per page (default: 30)
GITHUB_MAX_PAGES=2              # Max pages to fetch (default: 2)
ALLOWED_LICENSES=MIT,Apache-2.0,BSD-2-Clause,BSD-3-Clause,CC0-1.0,ISC

# Arxiv Service
# No configuration needed - uses public API
```

---

## MCP Server Update

**Version**: 4.0.0
**Total Tools**: 17 (was 14)

### New Tools:
- `get_recent_github_repos` - Track recent repository updates
- `search_arxiv_advanced` - Advanced field-specific search
- `get_recent_arxiv_papers` - Get recent paper submissions

### Health Check:
```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "dataset-scraper-mcp-server",
  "version": "4.0.0",
  "total_tools": 17
}
```

---

## Error Handling

Both services include comprehensive error handling:

- **Network Errors**: Retry with backoff
- **Rate Limiting**: Automatic waiting
- **Malformed Responses**: Graceful degradation
- **Timeout Handling**: 30-second timeouts
- **HTTP Errors**: Clear error messages

---

## Future Enhancements

Potential additions:
- **GitHub GraphQL API**: For more efficient queries
- **Arxiv Bulk Download**: OAI-PMH for bulk harvesting
- **Caching Layer**: Redis for response caching
- **Webhook Support**: Real-time repo updates
- **Advanced ML Categories**: LLM-based categorization
- **Citation Network Analysis**: Build paper relationship graphs

---

## References

- [GitHub REST API Documentation](https://docs.github.com/en/rest)
- [Arxiv API User Manual](http://arxiv.org/help/api/user-manual)
- [Arxiv API Terms of Use](https://info.arxiv.org/help/api/tou.html)
- [Replit MCP Integration](https://modelcontextprotocol.io/)
