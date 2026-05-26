# AI Productivity Digital Twin

> **Technical Documentation**: See [TECHNICAL_DOCUMENTATION.md](./TECHNICAL_DOCUMENTATION.md) for architecture, scaling, and production considerations.

## Problem Statement

Modern knowledge workers struggle with understanding their own productivity patterns and burnout risk. Traditional productivity tools focus on task management, but fail to provide insights into work behavior, stress accumulation, and productivity optimization at a personal level.

This system solves the problem of **data-driven self-awareness** for individual productivity and well-being. It observes work behavior patterns, derives meaningful features from activity data, predicts burnout risk using explainable ML models, and provides actionable recommendations based on individual work patterns.

## What This System Does

- **Observes**: Collects and stores work behavior data (activity patterns, time distribution, work intensity metrics)
- **Analyzes**: Derives features from raw behavioral data to understand work patterns
- **Predicts**: Uses explainable machine learning models to assess burnout risk
- **Recommends**: Provides data-driven, personalized productivity recommendations based on observed patterns and predicted risks

## What This System Does NOT Solve

This system explicitly does NOT:

- **Task management**: This is not a to-do list, project management tool, or task tracker
- **Chat interface**: This is not a chatbot or conversational AI assistant
- **Team collaboration**: This is designed for individual productivity analysis, not team coordination
- **Real-time notifications**: This does not send alerts or interrupt work flow
- **Calendar management**: This does not schedule meetings or manage calendar events
- **Deep learning predictions**: Uses only explainable, interpretable models (scikit-learn, traditional ML)
- **Black-box recommendations**: All recommendations are traceable to observed data patterns

## High-Level Data Flow

1. **Data Collection**: User work behavior data (activity timestamps, session duration, work intensity metrics) is collected and sent to the API endpoints.

2. **Data Storage**: Raw behavioral data is stored in PostgreSQL via SQLAlchemy ORM. The database layer handles connection management and data persistence. **Note: A `DATABASE_URL` environment variable is required to start the application (e.g. `export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/ai_twin"`).**

3. **Feature Engineering**: The ML service retrieves historical data and transforms raw observations into meaningful features (e.g., average daily work hours, work pattern consistency, intensity variance, rest period distribution).

4. **Model Inference**: Trained explainable models (scikit-learn) process the engineered features to generate predictions. These include burnout risk scores and pattern classifications that can be explained through feature importance and decision paths.

5. **Recommendation Generation**: The services layer combines model predictions with historical patterns to generate actionable recommendations. These recommendations are based on specific patterns identified in the user's data (e.g., "Your work intensity spikes correlate with reduced performance the next day").

6. **API Response**: Recommendations and insights are returned through FastAPI endpoints, with response schemas validated via Pydantic models.

7. **Continuous Learning**: As new data arrives, features are recomputed and models can be retrained to adapt to evolving work patterns (future scaling consideration).

The system is designed to be transparent: users can understand why recommendations are made by examining the underlying data patterns and model features that contributed to each insight.

