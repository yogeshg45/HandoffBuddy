"""Dependency injection for shared clients initialized at startup."""

from groq import AsyncGroq
from app.config import get_settings

_groq_client = None


async def init_clients():
    """Initialize global clients at application startup."""
    global _groq_client
    s = get_settings()
    _groq_client = AsyncGroq(api_key=s.groq_api_key)


def get_groq() -> AsyncGroq:
    """Get Groq async client, raising if not initialized."""
    if _groq_client is None:
        raise RuntimeError("Groq not initialised. Did you call init_clients()?")
    return _groq_client

