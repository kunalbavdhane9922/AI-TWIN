"""
Event ingestion API endpoints.

This module handles the /events/log endpoint for accepting user behavior events.
Events are stored raw without preprocessing to enable flexible ML feature engineering.

SECURITY NOTE: Authentication is not implemented yet. This is intentional for
initial development and testing. In production, this endpoint MUST be protected
with authentication to prevent unauthorized event injection and ensure data integrity.
"""
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime

from schemas.event import EventCreate, EventResponse
from models.event import Event
from database.dependencies import get_db

router = APIRouter(prefix="/events", tags=["events"])
logger = logging.getLogger(__name__)


@router.post("/log", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def log_event(
    event: EventCreate,
    db: Session = Depends(get_db)
):
    """
    Ingest a user behavior event.
    
    Accepts raw events and stores them exactly as received. No preprocessing
    is performed at ingestion time to preserve maximum flexibility for future
    ML feature engineering.
    
    Args:
        event: Validated event data from request body
        db: Database session (injected via dependency)
    
    Returns:
        EventResponse with stored event details
    
    Raises:
        HTTPException: On database errors (500)
    
    TODO: Implement rate limiting to prevent abuse
    TODO: Add authentication middleware to verify user_id matches authenticated user
    TODO: Consider batching endpoint for high-volume clients (accept array of events)
    """
    try:
        # Create event record - storing exactly as received
        # We preserve the client-provided timestamp to maintain accuracy of
        # when events actually occurred (not when they were received)
        db_event = Event(
            user_id=event.user_id,
            event_type=event.event_type.value,  # Store enum value as string
            timestamp=event.timestamp,
            metadata=event.metadata  # Store JSON as-is
        )
        
        db.add(db_event)
        db.commit()
        db.refresh(db_event)  # Refresh to get the generated ID
        
        return EventResponse(
            event_id=db_event.id,
            user_id=db_event.user_id,
            event_type=db_event.event_type,
            timestamp=db_event.timestamp,
            status="stored"
        )
    
    except Exception as e:
        # Rollback on any error to maintain database consistency
        db.rollback()
        # Log detailed error securely for internal troubleshooting
        logger.error("Failed to store event in database", exc_info=True)
        # Return generic error to client to prevent information leakage
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An internal server error occurred while storing the event."
        )

