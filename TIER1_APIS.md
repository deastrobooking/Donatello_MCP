# Tier 1 APIs for Donatello MCP

## Overview

The Tier 1 APIs provide essential capabilities that every AI assistant needs. These are the "non-negotiable" essentials that bridge the gap between LLM limitations and real-world utility.

## Categories

### 1. Web Search & Browser Navigation

LLMs have a knowledge cutoff and cannot know about recent events or current information. These APIs bridge the "timeliness gap."

#### `search_web(query, max_results=5)`
Search the web for information.

**Parameters:**
- `query` (string): Search query
- `max_results` (integer): Maximum number of results (1-20), default: 5

**Returns:**
```json
[
  {
    "title": "Page Title",
    "url": "https://example.com",
    "snippet": "Preview text from the page..."
  }
]
```

**Example:**
```python
result = await search_web("latest Python 3.12 features", max_results=3)
```

#### `navigate_to(url)`
Fetch and parse content from a specific webpage.

**Parameters:**
- `url` (string): URL to fetch

**Returns:**
```json
{
  "url": "https://example.com",
  "title": "Page Title",
  "content": "Full text content...",
  "status_code": 200,
  "content_type": "text/html",
  "full_length": 15000
}
```

**Example:**
```python
result = await navigate_to("https://docs.python.org/3.12/whatsnew/3.12.html")
```

---

### 2. Filesystem & Document Access

User's most valuable data lives in their files. These APIs enable reading, writing, and searching files.

#### `read_file(path)`
Read content from a file.

**Parameters:**
- `path` (string): Path to file (relative or absolute within workspace)

**Returns:**
```json
{
  "path": "/home/runner/workspace/example.txt",
  "content": "File content here...",
  "size": 1024,
  "is_binary": false,
  "modified": 1698765432.0
}
```

**Example:**
```python
result = await read_file("README.md")
```

#### `write_file(path, content)`
Write content to a file (creates or overwrites).

**Parameters:**
- `path` (string): Path to file
- `content` (string): Content to write

**Returns:**
```json
{
  "success": true,
  "path": "/home/runner/workspace/output.txt",
  "size": 256
}
```

**Example:**
```python
result = await write_file("output.txt", "Hello, World!")
```

#### `list_directory(path=".", recursive=False)`
List files and directories in a path.

**Parameters:**
- `path` (string): Directory path, default: "."
- `recursive` (boolean): Whether to list recursively, default: false

**Returns:**
```json
{
  "path": "/home/runner/workspace",
  "files": [
    {
      "name": "README.md",
      "size": 2048,
      "modified": 1698765432.0
    }
  ],
  "directories": ["src", "tests"],
  "total_files": 15,
  "total_directories": 3
}
```

**Example:**
```python
result = await list_directory("src", recursive=True)
```

#### `search_files(query, path=".", file_pattern="*")`
Search for files containing specific text.

**Parameters:**
- `query` (string): Text to search for
- `path` (string): Directory to search in, default: "."
- `file_pattern` (string): File pattern to match (e.g., "*.py"), default: "*"

**Returns:**
```json
{
  "query": "def process",
  "path": "/home/runner/workspace",
  "pattern": "*.py",
  "files_found": 3,
  "results": [
    {
      "file": "src/main.py",
      "matches": 2,
      "lines": [
        [15, "def process_data(items):"],
        [42, "    result = process_item(item)"]
      ]
    }
  ]
}
```

**Example:**
```python
result = await search_files("TODO", path="src", file_pattern="*.py")
```

---

### 3. Code Execution (Sandboxed)

For tasks involving data analysis, math, or testing code, the LLM can execute and see results instead of theorizing.

#### `execute_code(language, code)`
Execute code in a sandboxed environment with timeout and resource limits.

**Parameters:**
- `language` (string): Programming language ('python', 'javascript', or 'shell')
- `code` (string): Code to execute

**Returns:**
```json
{
  "stdout": "Output from the program...",
  "stderr": "",
  "exit_code": 0,
  "status": "success"
}
```

**Statuses:**
- `success`: Code executed successfully (exit code 0)
- `error`: Code failed (non-zero exit code)
- `timeout`: Execution exceeded time limit (30 seconds)

**Example - Python:**
```python
code = """
import math
print(f"Pi = {math.pi:.4f}")
print(f"Sqrt(2) = {math.sqrt(2):.4f}")
"""
result = await execute_code("python", code)
```

**Example - JavaScript:**
```python
code = """
const data = [1, 2, 3, 4, 5];
const sum = data.reduce((a, b) => a + b, 0);
console.log(`Sum: ${sum}`);
console.log(`Average: ${sum / data.length}`);
"""
result = await execute_code("javascript", code)
```

**Example - Shell:**
```python
code = """
echo "Current directory: $(pwd)"
ls -la
"""
result = await execute_code("shell", code)
```

#### `install_package(language, package_name)`
Install a package for the specified language (with user permission).

**Parameters:**
- `language` (string): Programming language ('python' or 'javascript')
- `package_name` (string): Package name to install

**Returns:**
```json
{
  "package": "requests",
  "language": "python",
  "status": "success",
  "stdout": "Successfully installed requests-2.31.0",
  "stderr": "",
  "exit_code": 0
}
```

**Example:**
```python
result = await install_package("python", "requests")
```

---

## Safety & Security

### Filesystem Safety
- All filesystem operations are restricted to the workspace directory
- Maximum file size: 10MB
- Binary files are handled separately from text files
- Invalid paths outside workspace are rejected

### Code Execution Safety
- **Timeout**: 30 seconds maximum per execution
- **Output limit**: 100KB maximum output size
- **Isolation**: Code runs in temporary directories
- **No destructive operations**: Cannot access system files or network (except for package installation)

### Web Access
- **Timeout**: 30 seconds for HTTP requests
- **Content limit**: 10,000 characters returned (full_length field shows actual size)
- **Safe parsing**: Removes scripts, styles, navigation elements before returning content

---

## MCP Server Information

**Server Version:** 3.0.0

**Total Tools:** 14
- 6 Dataset Scraping Tools
- 8 Tier 1 API Tools

**Access:**
- Endpoint: `http://localhost:8000/mcp`
- Authentication: Bearer token (SESSION_SECRET)
- Health Check: `http://localhost:8000/health`

**Server Info Resource:** `data://server-info`

---

## Usage Examples

### Example 1: Research Assistant
```python
# Search for recent information
search_results = await search_web("quantum computing breakthroughs 2024")

# Fetch detailed content
for result in search_results:
    content = await navigate_to(result["url"])
    # Process content...
```

### Example 2: Code Analysis
```python
# Find all TODO comments
todos = await search_files("TODO", path="src", file_pattern="*.py")

# Read specific files
for file in todos["results"]:
    content = await read_file(file["file"])
    # Analyze content...
```

### Example 3: Data Processing
```python
# Execute data analysis code
code = """
import pandas as pd
data = {'A': [1, 2, 3], 'B': [4, 5, 6]}
df = pd.DataFrame(data)
print(df.describe())
"""
result = await execute_code("python", code)

# Save results
await write_file("analysis_results.txt", result["stdout"])
```

---

## Implementation Details

**Technology Stack:**
- Web Search: DuckDuckGo Search (no API key required)
- Web Fetching: httpx with BeautifulSoup4
- Filesystem: Python pathlib with safety constraints
- Code Execution: subprocess with asyncio timeouts

**Dependencies:**
- `duckduckgo-search`: Web search functionality
- `httpx`: Async HTTP client
- `beautifulsoup4`: HTML parsing
- `lxml`: XML/HTML parsing backend

**Source Code:**
- `src/tier1/web_search.py`: Web search and navigation
- `src/tier1/filesystem.py`: Filesystem operations
- `src/tier1/code_exec.py`: Code execution engine
- `app.py`: MCP tool definitions

---

## Troubleshooting

**Web Search Not Working:**
- Check internet connectivity
- DuckDuckGo may rate-limit requests
- Try reducing `max_results`

**File Not Found:**
- Verify path is relative to workspace
- Use `list_directory()` to check available files
- Check file permissions

**Code Execution Timeout:**
- Reduce computation complexity
- Check for infinite loops
- Consider breaking into smaller chunks

**Package Installation Fails:**
- Check package name spelling
- Ensure package exists in package manager
- Review stderr output for specific error

---

## Future Enhancements

Potential additions:
- Database query execution
- Image generation and manipulation
- Email and calendar integration
- Real-time data streaming
- Multi-file transactions
- Version control operations (git)
