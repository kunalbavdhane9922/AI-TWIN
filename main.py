"""
Main FastAPI application entry point.

This is the root of the API server. It configures the FastAPI app,
registers routers, and handles application-level settings.
"""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api import events, recommendations

# Create FastAPI app instance
app = FastAPI(
    title="AI Productivity Digital Twin API",
    description="API for ingesting and analyzing user productivity behavior",
    version="0.1.0"
)

# Configure CORS
# In production, this should be restricted to specific origins
# We allow configuration via environment variable for flexibility
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:8000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(events.router)
app.include_router(recommendations.router)


@app.get("/")
def root():
    """
    Health check endpoint.
    """
    return {
        "status": "healthy",
        "service": "AI Productivity Digital Twin API"
    }
