# Dataset Scraper MCP Server

A comprehensive web scraping and dataset creation system with MCP (Model Context Protocol) integration for LLMs. This server provides tools to scrape GitHub repositories, Arxiv papers, and process custom files (PDFs, images) into high-quality datasets stored in Parquet and JSONL formats.

## Features

### Data Sources
- **GitHub Scraper**: Extract code, documentation, and metadata from GitHub repositories
- **Arxiv Scraper**: Search and download academic papers with metadata extraction
- **Custom File Processing**: Parse PDFs and images with OCR support

### Processing Pipeline
- **LLM Verification**: Optional data quality verification using your own LLM API
- **Data Cleaning**: Automated data normalization and cleaning
- **Data Expansion**: Add contextual information using LLM
- **Multi-format Support**: Save datasets in both Parquet (efficient) and JSONL (human-readable)

### Review System
- **Human Review**: Save datasets for manual review before finalizing
- **Approval Workflow**: Approve and finalize datasets after review
- **Quality Control**: Track verification status and data quality metrics

## Installation

Dependencies are already installed via Replit's package manager:
- Web scraping: `beautifulsoup4`, `requests`, `aiohttp`
- GitHub/Arxiv: `PyGithub`, `arxiv`
- PDF/Image parsing: `pdfplumber`, `PyPDF2`, `pytesseract`, `pdf2image`, `Pillow`
- Data storage: `pandas`, `pyarrow`

## Configuration

### Required Environment Variables

1. **SESSION_SECRET**: Required for MCP server authentication
   ```bash
   SESSION_SECRET=your-secure-token-here
   ```

2. **GITHUB_TOKEN** (Optional): For higher GitHub API rate limits
   ```bash
   GITHUB_TOKEN=your-github-token
   ```

3. **LLM_API_KEY** (Optional): For LLM-based data verification
   ```bash
   LLM_API_KEY=your-llm-api-key
   LLM_API_URL=https://api.openai.com/v1/chat/completions
   ```

## MCP Tools

### 1. scrape_github_repository
Scrape a GitHub repository and create a dataset from code files.

```python
{
  "repo_name": "owner/repo",
  "verify_with_llm": false,  # Optional: use LLM verification
  "save_for_review": true    # Save for manual review
}
```

### 2. search_arxiv_papers
Search and scrape Arxiv papers into a dataset.

```python
{
  "query": "machine learning",
  "max_results": 10,
  "download_pdfs": false,    # Download and parse PDFs
  "verify_with_llm": false,
  "save_for_review": true
}
```

### 3. process_custom_files
Process PDF or image files into a dataset.

```python
{
  "file_paths": ["./data/paper1.pdf", "./data/diagram.png"],
  "dataset_name": "my_dataset",
  "verify_with_llm": false,
  "save_for_review": true
}
```

### 4. list_pending_reviews
List all datasets waiting for review and approval.

### 5. approve_dataset
Approve a dataset and save to final storage.

```python
{
  "review_file": "./data/review/dataset_review.json",
  "save_format": "both"  # "parquet", "jsonl", or "both"
}
```

### 6. get_dataset_info
Get statistics and information about a dataset.

```python
{
  "dataset_path": "./data/parquet/my_dataset.parquet"
}
```

## Data Storage

### Directory Structure
```
data/
├── parquet/          # Compressed Parquet datasets (primary storage)
├── jsonl/            # Human-readable JSONL datasets (debugging)
├── review/           # Datasets pending human review
└── pdfs/             # Downloaded PDF files from Arxiv
```

### Data Formats

**Parquet** (Primary - Recommended for training):
- Columnar storage format
- Efficient compression (zstd)
- Fast reads with Pandas/Spark
- Schema-enforced
- Used by HuggingFace Datasets

**JSONL** (Secondary - Recommended for inspection):
- Human-readable
- Line-by-line format
- Easy to grep/filter
- Good for debugging

## Usage Examples

### Example 1: Scrape a Python Repository
```python
# Via MCP tool call
result = await scrape_github_repository(
    repo_name="pallets/flask",
    verify_with_llm=False,
    save_for_review=True
)
```

### Example 2: Create ML Paper Dataset
```python
# Search Arxiv and create dataset
result = await search_arxiv_papers(
    query="machine learning neural networks",
    max_results=20,
    download_pdfs=True,
    save_for_review=True
)

# Review and approve
pending = await list_pending_reviews()
await approve_dataset(
    review_file=pending[0]["file_path"],
    save_format="both"
)
```

### Example 3: Process Research PDFs
```python
# Process custom PDFs
result = await process_custom_files(
    file_paths=[
        "./research/paper1.pdf",
        "./research/paper2.pdf"
    ],
    dataset_name="research_papers",
    verify_with_llm=True
)
```

## API Endpoints

- **MCP Server**: `http://localhost:8000/mcp/`
- **Health Check**: `http://localhost:8000/health`
- **Welcome Page**: `http://localhost:8000/`

## Development

Run the server locally:
```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

## Best Practices

1. **Use Review System**: Always review data before finalizing datasets
2. **Parquet for Training**: Use Parquet format for actual model training
3. **JSONL for Debugging**: Keep JSONL files for quick inspection
4. **LLM Verification**: Enable for high-quality datasets (requires API key)
5. **Rate Limits**: Use GITHUB_TOKEN for higher API limits
6. **Batch Processing**: Process data in manageable batches

## Architecture

```
User/LLM Client
    ↓
MCP Server (FastMCP)
    ↓
Data Pipeline
    ↓
┌─────────────┬──────────────┬────────────┐
│   Scrapers  │   Parsers    │ LLM Verify │
│  (GitHub,   │ (PDF, Image) │  (Optional)│
│   Arxiv)    │              │            │
└─────────────┴──────────────┴────────────┘
    ↓
Storage (Parquet + JSONL)
    ↓
Review System → Approval → Final Datasets
```

## License

See project license for details.
