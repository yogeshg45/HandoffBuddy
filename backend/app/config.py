"""Configuration management using Pydantic Settings with caching."""

from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    groq_api_key: str
    groq_model: str = "llama-3.1-70b-versatile"
    embedding_model: str = "all-MiniLM-L6-v2"
    chroma_persist_dir: str = "./chroma_store"
    chroma_collection: str = "project_handoff"
    github_token: str
    github_repo_owner: str
    github_repo_name: str
    jira_base_url: str
    jira_email: str
    jira_api_token: str
    confluence_base_url: str
    confluence_space_key: str
    app_env: str = "development"
    log_level: str = "INFO"
    cors_origins: List[str] = ["http://localhost:3000"]

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache
def get_settings() -> Settings:
    """Get cached Settings instance. Called once per process."""
    return Settings()
