"""
SQLAlchemy model for storing raw user behavior events.

CRITICAL DESIGN DECISION: We store RAW events without any preprocessing.

Why raw storage is essential for ML evolution:
1. Model flexibility: As we learn more about what features matter, we can
   recompute features from raw data without losing information
2. Data reprocessing: If feature engineering logic changes, we can rebuild
   features without re-ingesting historical data
3. New event types: Raw storage allows us to add new event types without
   schema migrations that lose old data
4. Auditing: Raw events provide a complete audit trail for debugging and
   understanding model behavior
5. Research: Future research questions can be answered by querying raw events
   in ways we haven't anticipated yet

We intentionally avoid:
- Aggregating events at ingestion time
- Pre-computing features during storage
- Transforming or normalizing data before persistence
"""
from sqlalchemy import Column, String, DateTime, Integer, JSON, Index
from sqlalchemy.sql import func
from database.config import Base


class Event(Base):
    """
    Raw event storage model.
    
    Stores every user behavior event exactly as received, with minimal
    processing (only timestamp normalization).
    """
    __tablename__ = "events"
    
    # Primary key - auto-incrementing integer for efficient indexing
    id = Column(Integer, primary_key=True, index=True)
    
    # Required fields from ingestion
    user_id = Column(String, nullable=False, index=True, comment="User identifier")
    event_type = Column(String, nullable=False, index=True, comment="Type of event: task_start, task_end, context_switch")
    timestamp = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), comment="When the event occurred")
    
    # Optional metadata stored as JSON for flexibility
    # This allows schema evolution without migrations as we learn what metadata is useful
    event_metadata = Column("metadata", JSON, nullable=True, comment="Flexible metadata: task_type, device, session_id, etc.")
    
    # Audit fields
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, comment="When this record was created in the database")
    
    # Composite index for common query patterns: user + time range
    # TODO: Consider partitioning by user_id or date if table grows very large
    __table_args__ = (
        Index('idx_user_timestamp', 'user_id', 'timestamp'),
    )
    
    def __repr__(self):
        return f"<Event(id={self.id}, user_id={self.user_id}, event_type={self.event_type}, timestamp={self.timestamp})>"

