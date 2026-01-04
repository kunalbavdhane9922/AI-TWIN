"""
Pydantic schemas for event ingestion API.

These schemas validate incoming requests and ensure data quality
before persistence. They also define the API contract.
"""
from pydantic import BaseModel, Field, validator
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any
from enum import Enum


class EventType(str, Enum):
    """Valid event types that the system recognizes."""
    TASK_START = "task_start"
    TASK_END = "task_end"
    CONTEXT_SWITCH = "context_switch"


class EventCreate(BaseModel):
    """
    Schema for incoming event ingestion requests.
    
    Strict validation ensures:
    - Required fields are present
    - Event types are valid
    - Timestamps are parseable
    - Metadata structure is valid JSON
    """
    user_id: str = Field(..., min_length=1, max_length=255, description="User identifier")
    event_type: EventType = Field(..., description="Type of event being logged")
    timestamp: datetime = Field(..., description="When the event occurred (ISO 8601 format)")
    
    # Optional metadata fields that are commonly used
    # We accept arbitrary JSON here for flexibility, but document common fields
    metadata: Optional[Dict[str, Any]] = Field(
        None,
        description="Optional event metadata. Common fields: task_type, device, session_id"
    )
    
    @validator('timestamp')
    def validate_timestamp(cls, v):
        """
        Ensure timestamp is not in the future (reasonable sanity check).
        
        Handles both timezone-aware and naive datetimes by normalizing to UTC.
        """
        # Normalize to UTC for comparison
        if v.tzinfo is None:
            # If naive, assume UTC (common for ISO 8601 without timezone)
            v_utc = v.replace(tzinfo=timezone.utc)
        else:
            # If timezone-aware, convert to UTC
            v_utc = v.astimezone(timezone.utc)
        
        now_utc = datetime.now(timezone.utc)
        
        # Allow slight clock skew (5 minutes) for distributed systems
        max_future = now_utc + timedelta(minutes=5)
        if v_utc > max_future:
            raise ValueError("Event timestamp cannot be more than 5 minutes in the future")
        
        return v
    
    class Config:
        schema_extra = {
            "example": {
                "user_id": "user_12345",
                "event_type": "task_start",
                "timestamp": "2024-01-15T10:30:00Z",
                "metadata": {
                    "task_type": "coding",
                    "device": "laptop",
                    "session_id": "session_abc123"
                }
            }
        }


class EventResponse(BaseModel):
    """
    Response schema after event is successfully stored.
    
    Returns the persisted event ID and confirms successful ingestion.
    """
    event_id: int = Field(..., description="Database ID of the stored event")
    user_id: str = Field(..., description="User identifier")
    event_type: str = Field(..., description="Type of event that was stored")
    timestamp: datetime = Field(..., description="Event timestamp")
    status: str = Field(default="stored", description="Ingestion status")
    
    class Config:
        schema_extra = {
            "example": {
                "event_id": 12345,
                "user_id": "user_12345",
                "event_type": "task_start",
                "timestamp": "2024-01-15T10:30:00Z",
                "status": "stored"
            }
        }

