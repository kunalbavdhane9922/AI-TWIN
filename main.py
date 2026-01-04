"""
Main FastAPI application entry point.

This is the root of the API server. It configures the FastAPI app,
registers routers, and handles application-level settings.
"""
from fastapi import FastAPI
from api import events, recommendations

# Create FastAPI app instance
app = FastAPI(
    title="AI Productivity Digital Twin API",
    description="API for ingesting and analyzing user productivity behavior",
    version="0.1.0"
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

