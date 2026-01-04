"""
Dependency injection for database sessions.

FastAPI dependency that provides a database session to each request
and ensures proper cleanup after the request completes.
"""
from database.config import SessionLocal


def get_db():
    """
    FastAPI dependency that yields a database session.
    
    Ensures the session is closed after the request completes,
    even if an exception occurs.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

