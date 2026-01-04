"""
Pydantic schemas for recommendation API requests and responses.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum


class RecommendationPriority(str, Enum):
    """Priority levels for recommendations."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class RecommendationResponse(BaseModel):
    """
    Schema for a single recommendation.
    
    Each recommendation is directly tied to observable features and provides
    actionable advice based on user behavior patterns.
    """
    id: str = Field(..., description="Unique identifier for the recommendation")
    title: str = Field(..., description="Short, descriptive title")
    priority: RecommendationPriority = Field(..., description="Priority level: high, medium, or low")
    trigger_condition: str = Field(..., description="Specific condition that triggered this recommendation")
    explanation: str = Field(..., description="Explanation of why this recommendation matters")
    suggested_action: str = Field(..., description="Concrete, actionable steps to address the issue")
    related_features: List[str] = Field(..., description="Feature names that contributed to this recommendation")
    
    class Config:
        schema_extra = {
            "example": {
                "id": "context_switch_high",
                "title": "High Task Switching Detected",
                "priority": "high",
                "trigger_condition": "Context switch rate is 9.2 per hour (≥8/hour)",
                "explanation": "You're switching tasks 9.2 times per hour. This high switching rate interrupts your focus and reduces productivity. Each switch has a cognitive cost as your brain reorients to new tasks.",
                "suggested_action": "Try task batching: group related tasks together and handle them in dedicated time blocks. Schedule 45-60 minute focus sessions. Minimize interruptions by silencing notifications during focused work time.",
                "related_features": ["context_switch_rate"]
            }
        }


class RecommendationsRequest(BaseModel):
    """
    Request schema for getting recommendations.
    
    Requires features (from feature engineering) and optionally accepts
    pre-computed predictions.
    """
    user_id: str = Field(..., description="User identifier")
    features: Dict[str, Optional[float]] = Field(
        ...,
        description="Behavioral features from feature engineering pipeline"
    )
    burnout_prediction: Optional[int] = Field(
        None,
        description="Optional pre-computed burnout prediction (0 or 1)"
    )
    burnout_confidence: Optional[float] = Field(
        None,
        ge=0.0,
        le=1.0,
        description="Optional confidence in burnout prediction (0-1)"
    )
    
    class Config:
        schema_extra = {
            "example": {
                "user_id": "user_12345",
                "features": {
                    "focus_duration_avg": 12.5,
                    "context_switch_rate": 9.2,
                    "late_night_work_ratio": 0.42,
                    "session_fragmentation_score": 0.68
                },
                "burnout_prediction": 1,
                "burnout_confidence": 0.75
            }
        }


class RecommendationsResponse(BaseModel):
    """
    Response schema containing list of recommendations.
    """
    user_id: str = Field(..., description="User identifier")
    recommendations: List[RecommendationResponse] = Field(
        ...,
        description="List of recommendations, sorted by priority (high first)"
    )
    total_count: int = Field(..., description="Total number of recommendations")
    
    class Config:
        schema_extra = {
            "example": {
                "user_id": "user_12345",
                "recommendations": [
                    {
                        "id": "context_switch_high",
                        "title": "High Task Switching Detected",
                        "priority": "high",
                        "trigger_condition": "Context switch rate is 9.2 per hour (≥8/hour)",
                        "explanation": "You're switching tasks 9.2 times per hour...",
                        "suggested_action": "Try task batching...",
                        "related_features": ["context_switch_rate"]
                    }
                ],
                "total_count": 1
            }
        }

