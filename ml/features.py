"""
Feature Engineering Pipeline for User Behavior Analysis.

This module computes derived behavioral features from raw event data.
Features are designed to be interpretable and directly actionable.

Key Design Principles:
1. Features must be explainable - we can tell a user why they matter
2. Formulas are simple and transparent (no black boxes)
3. Defensive programming handles missing/noisy data gracefully
4. All features are computed from raw events (no preprocessing artifacts)
"""
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import and_, func

from models.event import Event


def get_events_for_day(db: Session, user_id: str, target_date: datetime) -> List[Event]:
    """
    Fetch all events for a specific user on a specific day.
    
    Args:
        db: Database session
        user_id: User identifier
        target_date: Date to fetch events for (timezone-aware or naive)
    
    Returns:
        List of Event objects, sorted by timestamp
    """
    # Normalize target_date to timezone-aware if needed
    if target_date.tzinfo is None:
        # Assume UTC if naive
        target_date = target_date.replace(tzinfo=timezone.utc)
    
    # Calculate day boundaries in UTC
    start_of_day = target_date.replace(hour=0, minute=0, second=0, microsecond=0)
    end_of_day = start_of_day + timedelta(days=1)
    
    events = db.query(Event).filter(
        and_(
            Event.user_id == user_id,
            Event.timestamp >= start_of_day,
            Event.timestamp < end_of_day
        )
    ).order_by(Event.timestamp).all()
    
    return events


def compute_focus_duration_avg(events: List[Event]) -> Optional[float]:
    """
    Compute average focus session duration in minutes.
    
    WHY THIS MATTERS:
    - Longer average focus durations indicate better ability to maintain
      concentration and deep work states
    - Research shows optimal focus sessions are typically 25-90 minutes
    - Declining average focus duration can signal burnout, distraction,
      or attention fragmentation
    - This is a core productivity metric that correlates with quality output
    
    Computation:
    - Pairs task_start and task_end events to compute session durations
    - Handles missing task_end events by using context_switch as session end
    - Filters out unrealistic durations (>8 hours = likely data error)
    
    Args:
        events: List of events for the day, sorted by timestamp
    
    Returns:
        Average focus duration in minutes, or None if insufficient data
    """
    if not events or len(events) < 2:
        return None
    
    durations = []
    active_sessions = {}  # session_id -> start_time
    
    # Define max reasonable duration (8 hours = 480 minutes)
    # This filters out data errors where task_end is missing for days
    MAX_DURATION_MINUTES = 480
    
    for event in events:
        event_time = event.timestamp
        
        if event.event_type == "task_start":
            # Start tracking a new focus session
            session_id = None
            if event.metadata and "session_id" in event.metadata:
                session_id = event.metadata["session_id"]
            else:
                # Generate implicit session ID if not provided
                session_id = f"implicit_{event.id}"
            
            active_sessions[session_id] = event_time
        
        elif event.event_type == "task_end":
            # End a focus session
            session_id = None
            if event.metadata and "session_id" in event.metadata:
                session_id = event.metadata["session_id"]
            else:
                # Find most recent task_start without a matching task_end
                # (handle case where session_id is missing)
                if active_sessions:
                    session_id = max(active_sessions.keys(), 
                                    key=lambda k: active_sessions[k])
            
            if session_id and session_id in active_sessions:
                duration = (event_time - active_sessions[session_id]).total_seconds() / 60.0
                
                # Defensive check: filter unrealistic durations
                if 0 < duration <= MAX_DURATION_MINUTES:
                    durations.append(duration)
                
                del active_sessions[session_id]
        
        elif event.event_type == "context_switch":
            # Context switch can implicitly end a session
            # Only if we have an active session and no explicit task_end came first
            if active_sessions:
                # End the most recent session
                session_id = max(active_sessions.keys(), 
                                key=lambda k: active_sessions[k])
                start_time = active_sessions[session_id]
                duration = (event_time - start_time).total_seconds() / 60.0
                
                if 0 < duration <= MAX_DURATION_MINUTES:
                    durations.append(duration)
                
                del active_sessions[session_id]
    
    # Handle sessions that never ended (still active at end of day)
    # These are valid but incomplete, so we don't count them in average
    # (could be counted differently in future if we want "active session" metrics)
    
    if not durations:
        return None
    
    return sum(durations) / len(durations)


def compute_context_switch_rate(events: List[Event]) -> Optional[float]:
    """
    Compute context switch rate per hour.
    
    WHY THIS MATTERS:
    - High context switch rates indicate task fragmentation and
      frequent interruption patterns
    - Research shows context switching has a cognitive cost (switching penalty)
    - Frequent switching correlates with reduced productivity and
      increased mental fatigue
    - This is a key indicator of focus disruption and workflow efficiency
    
    Computation:
    - Counts explicit context_switch events
    - Divides by total active work hours in the day
    - Active work hours = time span from first to last event
    
    Args:
        events: List of events for the day, sorted by timestamp
    
    Returns:
        Context switches per hour, or None if insufficient data
    """
    if not events or len(events) < 2:
        return None
    
    # Count explicit context switch events
    context_switches = sum(1 for e in events if e.event_type == "context_switch")
    
    # Calculate active work duration (first event to last event)
    time_span = (events[-1].timestamp - events[0].timestamp).total_seconds() / 3600.0
    
    # Defensive check: if time span is too short (< 5 minutes), might be noise
    if time_span < 0.083:  # Less than 5 minutes
        return None
    
    # Avoid division by zero
    if time_span == 0:
        return None
    
    return context_switches / time_span


def compute_late_night_work_ratio(events: List[Event]) -> Optional[float]:
    """
    Compute ratio of work done during late night hours (10 PM - 2 AM).
    
    WHY THIS MATTERS:
    - Late night work patterns are strongly correlated with burnout risk
    - Disrupts circadian rhythms and sleep quality
    - Chronic late night work reduces next-day performance
    - This feature directly addresses work-life balance and health indicators
    - High ratios suggest boundary issues between work and rest
    
    Computation:
    - Counts events occurring between 22:00 (10 PM) and 02:00 (2 AM)
    - Ratio = late_night_events / total_events
    - Uses local timezone if available in metadata, else assumes UTC
    
    Args:
        events: List of events for the day, sorted by timestamp
    
    Returns:
        Ratio between 0.0 and 1.0, or None if no events
    """
    if not events:
        return None
    
    late_night_count = 0
    total_count = len(events)
    
    # Define late night window: 22:00 (10 PM) to 02:00 (2 AM next day)
    LATE_NIGHT_START = 22  # 10 PM
    LATE_NIGHT_END = 2     # 2 AM
    
    for event in events:
        # Use UTC for simplicity (in production, might want timezone from metadata)
        # Convert to UTC if timezone-aware
        if event.timestamp.tzinfo:
            event_hour = event.timestamp.astimezone(timezone.utc).hour
        else:
            event_hour = event.timestamp.hour
        
        # Check if in late night window (22:00-23:59 or 00:00-01:59)
        if event_hour >= LATE_NIGHT_START or event_hour < LATE_NIGHT_END:
            late_night_count += 1
    
    return late_night_count / total_count if total_count > 0 else None


def compute_session_fragmentation_score(events: List[Event]) -> Optional[float]:
    """
    Compute session fragmentation score (0.0 = low fragmentation, 1.0 = high).
    
    WHY THIS MATTERS:
    - Fragmented work sessions indicate interruption patterns and
      difficulty maintaining focus
    - High fragmentation correlates with reduced productivity and
      increased cognitive load
    - This metric helps identify users who struggle with task completion
    - Fragmentation is a precursor to burnout as it prevents deep work
    
    Computation:
    - Calculates coefficient of variation (CV) of session durations
    - High CV = inconsistent session lengths = high fragmentation
    - Normalizes to 0-1 scale using sigmoid-like transformation
    - Low score = consistent, longer sessions (good)
    - High score = highly variable, many short sessions (bad)
    
    Args:
        events: List of events for the day, sorted by timestamp
    
    Returns:
        Fragmentation score between 0.0 and 1.0, or None if insufficient data
    """
    # First, compute session durations (reuse logic from focus_duration_avg)
    durations = []
    active_sessions = {}
    MAX_DURATION_MINUTES = 480
    
    for event in events:
        event_time = event.timestamp
        
        if event.event_type == "task_start":
            session_id = None
            if event.metadata and "session_id" in event.metadata:
                session_id = event.metadata["session_id"]
            else:
                session_id = f"implicit_{event.id}"
            active_sessions[session_id] = event_time
        
        elif event.event_type == "task_end":
            session_id = None
            if event.metadata and "session_id" in event.metadata:
                session_id = event.metadata["session_id"]
            else:
                if active_sessions:
                    session_id = max(active_sessions.keys(), 
                                    key=lambda k: active_sessions[k])
            
            if session_id and session_id in active_sessions:
                duration = (event_time - active_sessions[session_id]).total_seconds() / 60.0
                if 0 < duration <= MAX_DURATION_MINUTES:
                    durations.append(duration)
                del active_sessions[session_id]
        
        elif event.event_type == "context_switch":
            if active_sessions:
                session_id = max(active_sessions.keys(), 
                                key=lambda k: active_sessions[k])
                start_time = active_sessions[session_id]
                duration = (event_time - start_time).total_seconds() / 60.0
                if 0 < duration <= MAX_DURATION_MINUTES:
                    durations.append(duration)
                del active_sessions[session_id]
    
    # Need at least 2 sessions to compute variation
    if len(durations) < 2:
        return None
    
    # Compute coefficient of variation (std dev / mean)
    mean_duration = sum(durations) / len(durations)
    
    # Defensive check: avoid division by zero
    if mean_duration == 0:
        return None
    
    variance = sum((d - mean_duration) ** 2 for d in durations) / len(durations)
    std_dev = variance ** 0.5
    coefficient_of_variation = std_dev / mean_duration
    
    # Normalize to 0-1 scale using tanh (smooth sigmoid-like function)
    # CV of 1.0 (high variation) maps to ~0.76, CV of 2.0 maps to ~0.96
    # This gives interpretable scores where:
    # - < 0.3 = low fragmentation (consistent sessions)
    # - 0.3-0.6 = moderate fragmentation
    # - > 0.6 = high fragmentation (highly variable sessions)
    from math import tanh
    fragmentation_score = tanh(coefficient_of_variation)
    
    return fragmentation_score


def compute_daily_features(db: Session, user_id: str, target_date: datetime) -> Dict[str, Optional[float]]:
    """
    Compute all daily behavioral features for a user.
    
    This is the main entry point for feature engineering. It orchestrates
    fetching events and computing all features.
    
    Args:
        db: Database session
        user_id: User identifier
        target_date: Date to compute features for
    
    Returns:
        Dictionary of feature name -> value (None if insufficient data)
    """
    events = get_events_for_day(db, user_id, target_date)
    
    return {
        "focus_duration_avg": compute_focus_duration_avg(events),
        "context_switch_rate": compute_context_switch_rate(events),
        "late_night_work_ratio": compute_late_night_work_ratio(events),
        "session_fragmentation_score": compute_session_fragmentation_score(events),
    }

