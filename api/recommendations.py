"""
Recommendations API endpoints.

This module exposes the recommendation engine via FastAPI endpoints,
providing actionable, feature-driven productivity and burnout prevention advice.
"""
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from schemas.recommendation import (
    RecommendationsRequest,
    RecommendationsResponse,
    RecommendationResponse
)
from services.recommendations import RecommendationEngine
from database.dependencies import get_db

router = APIRouter(prefix="/recommendations", tags=["recommendations"])
logger = logging.getLogger(__name__)

# Global recommendation engine instance
# TODO: Consider dependency injection or request-scoped instances for production
recommendation_engine = RecommendationEngine()


@router.post("", response_model=RecommendationsResponse, status_code=status.HTTP_200_OK)
def get_recommendations(
    request: RecommendationsRequest,
    db: Session = Depends(get_db)
):
    """
    Get personalized productivity and burnout prevention recommendations.
    
    This endpoint accepts user features (from feature engineering) and
    generates actionable recommendations based on behavioral patterns.
    
    Recommendations are generated using a rule-based system that interprets
    features and ML predictions. Each recommendation includes:
    - Trigger condition (what pattern was detected)
    - Explanation (why it matters)
    - Suggested action (what to do about it)
    
    Args:
        request: Recommendations request with features and optional predictions
        db: Database session (injected via dependency)
    
    Returns:
        List of recommendations sorted by priority
    
    Raises:
        HTTPException: On validation errors or recommendation generation failures
    """
    try:
        # Validate that required features are present
        required_features = [
            'focus_duration_avg',
            'context_switch_rate',
            'late_night_work_ratio',
            'session_fragmentation_score'
        ]
        
        missing_features = [
            feat for feat in required_features
            if feat not in request.features
        ]
        
        if missing_features:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Missing required features: {missing_features}"
            )
        
        # Generate recommendations using the recommendation engine
        recommendations = recommendation_engine.generate_recommendations(
            features=request.features,
            burnout_prediction=request.burnout_prediction,
            burnout_confidence=request.burnout_confidence
        )
        
        # Convert recommendation dictionaries to Pydantic models
        recommendation_responses = [
            RecommendationResponse(**rec) for rec in recommendations
        ]
        
        return RecommendationsResponse(
            user_id=request.user_id,
            recommendations=recommendation_responses,
            total_count=len(recommendation_responses)
        )
    
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Log detailed error securely for internal troubleshooting
        logger.error("Failed to generate recommendations", exc_info=True)
        # Return generic error to client to prevent information leakage
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An internal server error occurred while generating recommendations."
        )

