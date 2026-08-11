"""
main.py — FastAPI application entry point.

Creates the app, configures CORS for the React frontend dev server,
creates all DB tables on startup, and mounts the API routers.

Design notes:
- CORS is configured to allow the Vite dev server (localhost:5173) by default.
  For production, restrict this to your actual domain.
- Tables are created via SQLAlchemy metadata.create_all() on startup.
  In production with frequent schema changes, use Alembic migrations instead.
- The /health endpoint is useful for deployment orchestration (Docker, k8s).
"""
import logging
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import engine, Base
from app.routers.copilot import router as copilot_router
from app.routers.complaints import router as complaints_router

# Import models to ensure they're registered with SQLAlchemy Base metadata
from app.models import complaint  # noqa: F401

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AIVOA — Pharma QMS Complaint Management API",
    description=(
        "AI-powered customer complaint intake and management for pharmaceutical "
        "manufacturing (API & FDF). Powered by LangGraph + Groq."
    ),
    version="1.0.0",
)

# CORS — allow the React frontend to call this API from the browser
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def create_tables():
    """Create all database tables on startup if they don't exist."""
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables ready.")


@app.get("/health", tags=["system"])
def health_check():
    """Health check endpoint for deployment monitoring."""
    return {"status": "healthy", "service": "AIVOA Complaint Management API"}


# Mount routers
app.include_router(copilot_router)
app.include_router(complaints_router)

# Mount demo-files directory as static files for the demo recording helper
_demo_files_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "demo-files")
if os.path.isdir(_demo_files_path):
    app.mount("/demo-files", StaticFiles(directory=_demo_files_path), name="demo-files")
    logger.info(f"Demo files mounted at /demo-files from {_demo_files_path}")

logger.info("AIVOA FastAPI application started.")
