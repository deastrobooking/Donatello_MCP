# PostgreSQL + pgvector Integration Guide

## Overview

Donatello MCP now uses PostgreSQL with pgvector extension for advanced LLM-powered features:
- **Semantic search** across dataset items using vector embeddings
- **LLM compliance checking** with context-aware analysis
- **Fast similarity queries** using HNSW indexes

## Architecture

### Vector Store Models

1. **DatasetEmbedding**
   - Stores vector embeddings (1536 dimensions) for dataset items
   - Supports semantic similarity search
   - Indexed with HNSW for sub-millisecond queries
   - Fields: content, content_type, embedding, tokens

2. **ComplianceCheck**
   - LLM-powered compliance validation results
   - Tracks issues, recommendations, and compliance scores
   - Links to similar compliant items for context
   - Fields: is_compliant, score, issues, recommendations

### Database Setup

The system uses Replit's managed PostgreSQL database with automatic credentials:
- `DATABASE_URL` - Full connection string
- `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`, `PGDATABASE` - Individual credentials

pgvector extension is enabled automatically during initialization.

## API Endpoints

### 1. Create Embedding
**POST** `/api/v1/vector/embeddings/`

Generate and store vector embedding for a dataset item.

```json
{
  "dataset_id": 1,
  "item_index": 0,
  "content": "Example code or text content",
  "content_type": "code"
}
```

**Response:**
```json
{
  "id": 1,
  "dataset_id": 1,
  "item_index": 0,
  "tokens": 42,
  "message": "Embedding created successfully"
}
```

### 2. Semantic Search
**POST** `/api/v1/vector/search/`

Find similar items using vector similarity.

```json
{
  "query": "How to implement authentication?",
  "dataset_id": 1,
  "content_type": "code",
  "top_k": 5
}
```

**Response:**
```json
[
  {
    "id": 1,
    "dataset_id": 1,
    "item_index": 0,
    "content": "Implementation of JWT authentication...",
    "similarity": 0.92
  }
]
```

### 3. Compliance Check
**POST** `/api/v1/vector/compliance/check/`

Run LLM-powered compliance validation.

```json
{
  "dataset_id": 1,
  "item_index": 0,
  "content": "Code to check",
  "check_type": "quality",
  "criteria": {
    "min_length": 50,
    "requires_documentation": true
  }
}
```

**Response:**
```json
{
  "id": 1,
  "is_compliant": true,
  "compliance_score": 0.85,
  "issues_found": [],
  "recommendations": ["Add type hints for better clarity"]
}
```

### 4. Compliance History
**GET** `/api/v1/vector/compliance/{dataset_id}/history/`

Retrieve compliance check history for a dataset.

## LLM Service Configuration

The LLM service requires an API key to function:

```bash
# Set in Replit Secrets
LLM_API_KEY=sk-your-openai-key-here
```

**Supported Features:**
- **Embeddings**: OpenAI `text-embedding-3-small` (1536 dimensions)
- **Compliance**: OpenAI `gpt-4o-mini` for analysis
- **Fallback**: Rule-based checking when LLM unavailable

## Usage Examples

### Python Client Example

```python
import httpx

# Generate embedding
async with httpx.AsyncClient() as client:
    response = await client.post(
        "http://localhost:8080/api/v1/vector/embeddings/",
        json={
            "dataset_id": 1,
            "item_index": 0,
            "content": "Your content here",
            "content_type": "text"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    print(response.json())

# Semantic search
response = await client.post(
    "http://localhost:8080/api/v1/vector/search/",
    json={
        "query": "Find similar items",
        "top_k": 5
    },
    headers={"Authorization": f"Bearer {token}"}
)
results = response.json()
```

### JavaScript/Frontend Example

```javascript
// Semantic search
const searchResults = await fetch('/api/v1/vector/search/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${token}`
  },
  body: JSON.stringify({
    query: 'authentication implementation',
    dataset_id: 1,
    top_k: 3
  })
});

const items = await searchResults.json();
console.log(items);
```

## Performance

### Vector Search Speed
- **HNSW Index**: Sub-millisecond queries on millions of vectors
- **Parameters**: `m=16`, `ef_construction=64` (balanced speed/recall)
- **Distance**: Cosine similarity (0-2 scale, lower is more similar)

### Compliance Checking
- **Average**: ~2-3 seconds per item (LLM API latency)
- **Batch**: Can process multiple items in parallel
- **Context**: Uses top 3 similar items for better analysis

## Best Practices

1. **Batch Embeddings**: Generate embeddings in batches for efficiency
2. **Index Tuning**: Adjust HNSW parameters based on dataset size
3. **Criteria Definition**: Define clear, measurable compliance criteria
4. **Cost Management**: Monitor OpenAI API usage (embeddings + completions)
5. **Fallback Mode**: System works without LLM, just limited features

## Database Indexes

The following indexes are automatically created:

```sql
-- Vector similarity search
CREATE INDEX dataset_embeddings_embedding_idx 
ON dataset_embeddings 
USING hnsw (embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64);
```

## Migration Notes

- Existing SQLite data can be migrated to Postgres
- Run `python -m backend.database.enable_pgvector` to set up pgvector
- All vector operations require `LLM_API_KEY` environment variable
- Replit's DATABASE_URL is automatically configured

## Troubleshooting

**Error: "LLM service not configured"**
- Set `LLM_API_KEY` in Replit Secrets
- Verify the key is valid

**Error: "pgvector extension not found"**
- Run `python -m backend.database.enable_pgvector`
- Ensure Postgres version supports pgvector

**Slow vector searches:**
- Check if HNSW index exists
- Tune `ef_search` parameter
- Consider reducing dimensions (future enhancement)

## Advanced Features (Future)

- [ ] Fine-tuned embedding models for domain-specific data
- [ ] Multi-modal embeddings (code + documentation)
- [ ] Automated compliance rule learning
- [ ] Real-time compliance scoring during scraping
- [ ] Vector-based deduplication
