"""
Database configuration and connection management.

This module handles SQLAlchemy engine creation, session factory,
and connection lifecycle. Designed to be simple initially with
room for connection pooling optimizations later.
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Database URL - Must be provided via environment variables in production
# Using PostgreSQL as specified.
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable must be set. Hardcoded credentials are not permitted.")

# Create engine with pool settings for production readiness
# TODO: Tune pool_size and max_overflow based on load testing
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,  # Verify connections before using
    echo=False  # Set to True for SQL query logging during development
)

# Session factory - each request gets its own session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for declarative models
Base = declarative_base()

