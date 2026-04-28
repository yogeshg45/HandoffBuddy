"""FastAPI application factory with lifespan management."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import get_settings
from app.dependencies import init_clients
from app.routers import ingest, query


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle: startup and shutdown."""
    # Startup
    await init_clients()
    yield
    # Shutdown (if needed, add cleanup here)


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title="Handoff Intelligence Agent",
        version="1.0.0",
        description="AI agent for cross-repository knowledge retrieval with LangGraph",
        lifespan=lifespan,
    )

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(ingest.router, prefix="/ingest", tags=["ingest"])
    app.include_router(query.router, prefix="/query", tags=["query"])

    # Health check endpoint
    @app.get("/health", tags=["health"])
    async def health():
        """Health check endpoint."""
        return {"status": "ok"}

    return app


app = create_app()
