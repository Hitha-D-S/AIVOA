"""
config.py — Application configuration loaded from environment variables.

Uses pydantic-settings which reads from .env file automatically.
All LLM model names and DB URL are configurable here so you can swap
models without touching business logic code.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Groq API key — NEVER hardcode; must be set in .env or system environment
    groq_api_key: str

    # Database URL — SQLite for local dev, PostgreSQL for production
    # Example PostgreSQL: postgresql+psycopg2://user:pass@localhost:5432/aivoa
    database_url: str = "sqlite:///./aivoa.db"

    # LLM model selection — configurable in case Groq deprecates a model
    # Assignment spec requires gemma2-9b-it; fallback to llama-3.1-8b-instant if deprecated
    extraction_model: str = "gemma2-9b-it"            # assignment-specified extraction model
    reasoning_model: str = "llama-3.3-70b-versatile"  # complex reasoning + CAPA

    # CORS origin for the React frontend
    frontend_url: str = "http://localhost:5173"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


# Singleton instance imported throughout the app
settings = Settings()
