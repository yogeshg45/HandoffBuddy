# Handoff Intelligence Agent

An AI-powered multi-source knowledge retrieval agent that answers questions about your project's technical decisions by autonomously searching and cross-referencing GitHub commits, Jira tickets, and Confluence documentation.

## Architecture

- **Backend**: FastAPI with LangGraph for multi-hop agent loops
- **Vector Store**: ChromaDB with local embeddings (all-MiniLM-L6-v2)
- **LLM**: Groq API (llama-3.1-70b-versatile)
- **Frontend**: Next.js with Tailwind CSS
- **Ingestors**: GitHub, Jira, Confluence

## Features

- ✅ Semantic search across three data sources simultaneously
- ✅ Multi-hop retrieval with cross-reference following (ReAct loop)
- ✅ Live-fetching of Jira tickets and GitHub commits via tools
- ✅ Streaming response tokens for real-time typewriter effect
- ✅ Automatic source citation extraction
- ✅ Idempotent ingestion (safe to re-run)
- ✅ Production-ready error handling and validation

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Groq API key
- GitHub personal access token
- Jira API token
- Confluence API token

### Setup

1. **Clone and navigate**:
   ```bash
   cd handoff-agent
   ```

2. **Create `.env` from template**:
   ```bash
   cp backend/.env.example backend/.env
   ```
   Fill in your API keys:
   ```
   GROQ_API_KEY=your_key
   GITHUB_TOKEN=ghp_xxxx
   GITHUB_REPO_OWNER=your-org
   GITHUB_REPO_NAME=your-repo
   JIRA_BASE_URL=https://yourorg.atlassian.net
   JIRA_EMAIL=you@org.com
   JIRA_API_TOKEN=your_token
   CONFLUENCE_BASE_URL=https://yourorg.atlassian.net/wiki
   CONFLUENCE_SPACE_KEY=ENG
   ```

3. **Start the application**:
   ```bash
   docker compose up --build
   ```

4. **Index data sources** (run these once at startup):
   ```bash
   curl -X POST http://localhost:8000/ingest/github
   curl -X POST http://localhost:8000/ingest/jira
   curl -X POST http://localhost:8000/ingest/confluence
   ```

5. **Open frontend**: http://localhost:3000

## API Endpoints

### Ingest
- `POST /ingest/github` - Index GitHub commits and PR reviews
- `POST /ingest/jira` - Index Jira issues and comments
- `POST /ingest/confluence` - Index Confluence pages

### Query
- `POST /query/` - Query the agent (returns full answer)
- `GET /query/stream?question=...` - Stream response tokens

## Project Structure

```
handoff-agent/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app factory
│   │   ├── config.py            # Settings with caching
│   │   ├── dependencies.py      # Client initialization
│   │   ├── routers/             # API endpoints
│   │   ├── services/
│   │   │   ├── vector_store.py  # ChromaDB wrapper
│   │   │   ├── ingestor/        # Source fetchers
│   │   │   └── agent/           # LangGraph components
│   │   └── models/              # Pydantic schemas
│   ├── tests/                   # Unit and integration tests
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── app/                     # Next.js pages
│   ├── components/              # React components
│   ├── package.json
│   ├── Dockerfile
│   └── tailwind.config.ts
├── docker-compose.yml
└── README.md
```

## Design Decisions

### Why LangGraph?
- Explicit state management without magic
- Built-in loop detection and tool execution
- Easy to reason about agent behavior

### Why local embeddings?
- all-MiniLM-L6-v2 is small, fast, and effective
- No API calls = no latency, no cost
- Privacy: embeddings never leave your infrastructure

### Why ChromaDB?
- Serverless, single-file database
- Perfect for small-to-medium knowledge bases
- Swappable: if you need to scale to Qdrant later, only `vector_store.py` changes

### Why app factory?
- Tests can inject dependencies without touching external services
- Zero risk of tests interacting with prod systems

### Why Pydantic validation on queries?
- `min_length=3` stops empty/garbage queries before reaching the agent
- `max_length=1000` prevents prompt injection attempts
- Always validate at the boundary

## Development

### Run tests
```bash
cd backend
pip install -r requirements.txt
pytest
```

### Local backend only
```bash
cd backend 
python -m uvicorn app.main:app --reload
```

### Local frontend only
```bash
cd frontend
npm install
npm run dev
```

## Performance

- **Ingest**: ~2-5 seconds per source
- **Query**: ~3-8 seconds (depending on tool calls)
- **Streaming**: First token in ~500ms

## Error Handling

- Invalid queries rejected at validation layer
- Ingest failures don't corrupt data (idempotent upserts)
- Agent errors caught and returned as 500 with details
- All external API failures caught and logged

## Security

- CORS restricted to localhost by default
- No credentials in logs
- `.env` never committed to git
- Groq and Jira tokens in environment only

## Future Enhancements

- [ ] Batch ingestion with progress tracking
- [ ] Query caching for identical questions
- [ ] Feedback loop to improve answer quality
- [ ] Support for Slack, Linear, Notion
- [ ] Advanced filtering by date range / author
- [ ] Answer confidence scoring

## License

MIT
