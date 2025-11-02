# API Keys Configuration

## Overview

Your Donatello MCP application is now configured with 4 AI providers for enhanced capabilities.

## Configured Providers

All providers are **active and available** ✅

### 1. OpenAI (Default Provider)
- **Status**: Active
- **Models**:
  - Embeddings: `text-embedding-3-small`
  - Chat: `gpt-4o-mini`
- **Use Cases**: Vector search, semantic similarity, compliance checking

### 2. Perplexity
- **Status**: Active
- **Models**:
  - Chat: `llama-3.1-sonar-small-128k-online`
- **Use Cases**: Research-focused data verification, web-connected analysis

### 3. Grok (X.AI)
- **Status**: Active
- **Models**:
  - Chat: `grok-beta`
- **Use Cases**: Alternative data processing, general analysis

### 4. Gemini (Google)
- **Status**: Active
- **Models**:
  - Embeddings: `embedding-001`
  - Chat: `gemini-pro`
- **Use Cases**: Alternative embeddings, data processing

## API Endpoints

### Check Available Providers
```bash
GET /api/v1/llm/providers
```

**Response:**
```json
{
  "available_providers": ["openai", "perplexity", "grok", "gemini"],
  "default_provider": "openai",
  "providers": {
    "openai": {
      "available": true,
      "models": {
        "embedding": "text-embedding-3-small",
        "chat": "gpt-4o-mini"
      }
    },
    "perplexity": { ... },
    "grok": { ... },
    "gemini": { ... }
  }
}
```

## Environment Variables

The following secrets are configured in Replit Secrets:
- `OPENAI_API_KEY`
- `PERPLEXITY_API_KEY`
- `GROK_API_KEY`
- `GEMINI_API_KEY`

These are automatically loaded when the backend starts.

## Backend Auto-Detection

The backend automatically detects which providers are available based on environment variables. If a provider's API key is not set, it will be marked as unavailable but won't cause errors.

## Vector Search Features

With OpenAI and Gemini configured, you now have access to:

1. **Semantic Search**: Find datasets by meaning, not just keywords
   ```bash
   POST /api/v1/vector/search
   {
     "query": "machine learning datasets",
     "top_k": 5
   }
   ```

2. **Compliance Checking**: LLM-powered data validation
   ```bash
   POST /api/v1/vector/compliance-check
   {
     "dataset_id": "123",
     "policy": "GDPR compliance"
   }
   ```

3. **Embeddings**: Convert text to vector representations
   ```bash
   POST /api/v1/vector/embed
   {
     "text": "Sample text to embed"
   }
   ```

## Provider Selection

The backend uses OpenAI as the default provider. Future updates may allow per-request provider selection.

## Cost Management

**Important**: Each provider has its own pricing structure:
- **OpenAI**: Pay-per-token (embeddings + chat)
- **Perplexity**: Subscription or pay-per-request
- **Grok**: X.AI pricing
- **Gemini**: Google Cloud pricing

Monitor your usage through each provider's dashboard.

## Troubleshooting

### Provider Not Available
If a provider shows `"available": false`:
1. Check that the API key is set in Replit Secrets
2. Restart the Backend API workflow
3. Verify the key is valid on the provider's platform

### API Errors
If you get API errors:
- Check API key validity
- Verify account has credits/active subscription
- Check provider's status page for outages

## Next Steps

With all providers configured, you can now:
1. ✅ Use vector similarity search for datasets
2. ✅ Run LLM-powered compliance checks
3. ✅ Generate embeddings for semantic analysis
4. ✅ Switch between providers for different use cases

## Documentation

For more details on using these features, see:
- `TIER1_APIS.md` - MCP Server Tier 1 APIs
- `replit.md` - Full project architecture
- Vector Search API: `/api/v1/vector/`
