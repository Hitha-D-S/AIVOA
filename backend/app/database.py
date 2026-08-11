"""
database.py — SQLAlchemy engine + session factory (MySQL via PyMySQL).

Driver: PyMySQL (pure-Python MySQL driver, no C compiler needed).
Connection URL format: mysql+pymysql://user:password@host:port/dbname

Pool settings are tuned for MySQL:
  - pool_recycle=3600  → recycles connections every hour to avoid MySQL's
                         8-hour idle timeout (wait_timeout) dropping them.
  - pool_pre_ping=True → tests each connection before use, silently
                         reconnects if it was dropped by the server.

The `get_db` generator is used as a FastAPI dependency (Depends(get_db))
so each request gets a fresh session, closed automatically on completion.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from app.config import settings

if settings.database_url.startswith("sqlite"):
    engine = create_engine(
        settings.database_url,
        connect_args={"check_same_thread": False},
        echo=False
    )
else:
    engine = create_engine(
        settings.database_url,
        pool_recycle=3600,
        pool_pre_ping=True,
        echo=False
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""
    pass


def get_db():
    """FastAPI dependency: yields a DB session, closes it after each request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
