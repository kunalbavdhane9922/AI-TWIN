# Technical Documentation: AI Productivity Digital Twin

## System Overview

A production system that ingests user behavior events, computes behavioral features, predicts burnout risk and productivity scores using explainable ML models, and generates actionable recommendations.

**What it does**: Observes work patterns → derives features → predicts risks → recommends interventions.

**What it doesn't do**: Real-time monitoring, task management, team collaboration, or deep learning predictions.

---

## Architecture

### High-Level Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐     ┌──────────────┐
│   Clients   │────▶│  FastAPI     │────▶│ PostgreSQL  │────▶│   Feature    │
│  (Events)   │     │  /events/log │     │   (Raw)     │     │  Engineering │
└─────────────┘     └──────────────┘     └─────────────┘     └──────────────┘
                                                                    │
                                                                    ▼
┌─────────────┐     ┌──────────────┐     ┌─────────────┐     ┌──────────────┐
│   Clients   │◀────│  FastAPI     │◀────│   ML        │◀────│  Predictions │
│ (Get Recs)  │     │ /recommends  │     │  Models     │     │   + Rules    │
└─────────────┘     └──────────────┘     └─────────────┘     └──────────────┘
```

### Component Breakdown

**1. Event Ingestion Layer** (`api/events.py`)
- Accepts raw behavior events (task_start, task_end, context_switch)
- Stores events in PostgreSQL without preprocessing
- No authentication (explicitly noted as TODO)
- No rate limiting (explicitly noted as TODO)

**2. Feature Engineering** (`ml/features.py`)
- Reads raw events from database
- Groups by user and day
- Computes 4 behavioral features:
  - `focus_duration_avg`: Average session length in minutes
  - `context_switch_rate`: Task switches per hour
  - `late_night_work_ratio`: Fraction of work after 10 PM
  - `session_fragmentation_score`: Variability of session lengths (0-1)

**3. ML Models** (`ml/models.py`, `ml/predict.py`)
- Binary classification: Burnout risk (Logistic Regression or Random Forest)
- Regression: Productivity score (Random Forest Regressor)
- Models stored locally with versioning (pickle files)
- Feature importance extraction for explainability

**4. Recommendation Engine** (`services/recommendations.py`)
- Rule-based system (not ML-generated recommendations)
- Maps feature patterns to actionable advice
- Hybrid approach: ML predicts risk, rules generate recommendations

**5. Recommendation API** (`api/recommendations.py`)
- Accepts features + optional predictions
- Returns prioritized recommendations with explanations

### Technology Stack

- **Backend**: FastAPI (Python)
- **Database**: PostgreSQL with SQLAlchemy ORM
- **ML**: scikit-learn (Logistic Regression, Random Forest)
- **Data Processing**: pandas, NumPy
- **No**: Deep learning, message queues, caching layers, authentication

---

## Data Flow

### Event Ingestion Flow

```
1. Client sends POST /events/log
   {
     "user_id": "user_123",
     "event_type": "task_start",
     "timestamp": "2024-01-15T10:30:00Z",
     "metadata": {"task_type": "coding", "device": "laptop"}
   }

2. FastAPI validates via Pydantic (schemas/event.py)
   - Validates event_type enum
   - Validates timestamp (no future events >5min)
   - Validates user_id format

3. SQLAlchemy stores raw event in PostgreSQL
   - No preprocessing
   - Preserves exact timestamp and metadata
   - Indexed on (user_id, timestamp)

4. Returns event_id and confirmation
```

**Why raw storage**: ML feature engineering evolves. Raw events allow recomputing features without data loss when formulas change.

### Feature Computation Flow

```
1. Feature engineering pipeline called (ml/features.py)
   compute_daily_features(db, user_id, target_date)

2. Query events for user + day
   SELECT * FROM events 
   WHERE user_id = ? AND timestamp >= ? AND timestamp < ?
   ORDER BY timestamp

3. Compute features from raw events
   - Pair task_start/task_end to compute durations
   - Count context_switch events per hour
   - Check timestamps for late-night window (22:00-02:00)
   - Compute coefficient of variation for fragmentation

4. Return feature dictionary (some values may be None if insufficient data)
   {
     "focus_duration_avg": 35.5,
     "context_switch_rate": 4.2,
     "late_night_work_ratio": 0.25,
     "session_fragmentation_score": 0.45
   }
```

### Prediction Flow

```
1. Client or service calls predictor
   predictor.predict_burnout_risk(features)

2. Load model from disk (if not already loaded)
   - Searches models/ directory for latest burnout_model_*.pkl
   - Loads model, scaler (if Logistic Regression), feature names

3. Validate features
   - Check all required features present
   - Handle missing values (returns error, doesn't impute)

4. Make prediction
   - Scale features if Logistic Regression
   - model.predict() → binary class
   - model.predict_proba() → confidence score

5. Confidence check
   - If confidence < 0.6, return None with error
   - Otherwise return (prediction, confidence, None)
```

### Recommendation Flow

```
1. Client sends POST /recommendations
   {
     "user_id": "user_123",
     "features": {...},
     "burnout_prediction": 1,
     "burnout_confidence": 0.75
   }

2. RecommendationEngine.generate_recommendations()
   - Iterates through rule checks:
     * _check_context_switching() → if rate >= 8/hour
     * _check_late_night_work() → if ratio >= 0.25
     * _check_focus_duration() → if < 15min or > 120min
     * _check_fragmentation() → if score > 0.6
     * _check_burnout_risk() → if prediction == 1 and confidence >= 0.6

3. Each rule returns recommendation dict if triggered
   {
     "id": "context_switch_high",
     "title": "...",
     "priority": "high",
     "trigger_condition": "Context switch rate is 9.2/hour (≥8/hour)",
     "explanation": "...",
     "suggested_action": "...",
     "related_features": ["context_switch_rate"]
   }

4. Sort by priority (HIGH → MEDIUM → LOW)

5. Return recommendations list
```

---

## Model Choice Trade-offs

### Why Logistic Regression and Random Forest?

**Logistic Regression (Burnout Classification)**
- **Pros**: Fully interpretable (coefficients directly explainable), fast inference, no hyperparameter tuning, works with small datasets
- **Cons**: Assumes linear relationships, can't capture complex interactions
- **When we use it**: When interpretability is paramount and dataset is small

**Random Forest (Burnout Classification, Productivity Regression)**
- **Pros**: Handles non-linear relationships, feature importance scores, robust to outliers, works out-of-the-box
- **Cons**: Less interpretable than linear models (but still explainable via feature importance), slower inference than LR, more parameters to tune
- **When we use it**: Default choice for better accuracy while maintaining some explainability

### Why NOT Deep Learning?

- **Explainability**: Neural networks are black boxes. We can't tell users "your burnout risk is high because the hidden layer 3 activation pattern..." 
- **Data requirements**: Deep learning needs large datasets (thousands of examples per class). We're targeting small datasets initially.
- **Deployment complexity**: Neural networks require GPU infrastructure for training, larger memory footprint, more complex serving infrastructure.
- **Overkill**: Our feature space is small (4 features). Traditional ML handles this easily.

### Why NOT Pure Rule-Based Predictions?

- **Pattern discovery**: ML can find non-obvious correlations (e.g., "users with moderate context switching BUT high late-night work have different burnout patterns").
- **Generalization**: Rules are brittle. ML generalizes to new patterns.
- **Calibration**: ML models provide probability scores (confidence), rules are binary.

### Hybrid Approach: ML Predictions + Rule-Based Recommendations

**ML predicts risk levels** (where ML excels: pattern recognition)
- Binary classification: "Are you at risk?" (0 or 1)
- Confidence scores: "How certain are we?" (0-1)

**Rules generate recommendations** (where rules excel: explainability and safety)
- Each recommendation tied to specific feature values
- Explainable: "Your context switch rate is 12/hour..."
- Safe: Recommendations align with established health principles
- Actionable: Concrete steps, not abstract advice

**Why this hybrid?** Pure ML recommendations can suggest unsafe behaviors if training data has biases. Rules ensure recommendations are grounded in domain knowledge.

---

## Failure Scenarios

### 1. Database Failures

**Scenario**: PostgreSQL connection fails or database is down.

**What happens**: 
- Event ingestion: Returns 500 error, events are lost (no retry logic)
- Feature computation: Fails silently or raises exception (depends on caller)
- Predictions: Not directly affected (models are on disk)

**Mitigation**: 
- Add connection pooling with retries
- Add dead letter queue for failed events
- Add database health checks

**Current state**: No mitigation (explicitly noted as TODO)

### 2. Model File Corruption or Missing

**Scenario**: Model pickle file is corrupted, deleted, or missing.

**What happens**: 
- `predictor.load_latest_burnout_model()` returns False
- `predict_burnout_risk()` returns `(None, None, "Burnout model not available")`
- Recommendation engine continues (just won't use burnout prediction)

**Mitigation**: 
- Model versioning (multiple versions stored)
- Model validation on load (check model.predict() works)
- Fallback to previous version if latest is corrupted

**Current state**: Graceful failure (returns None), but no automatic fallback

### 3. Missing or Invalid Features

**Scenario**: Feature engineering returns None for some features (insufficient data).

**What happens**: 
- Prediction: Returns error "Missing required features"
- Recommendation: Rule checks skip None values (no recommendation generated for that feature)
- Partial recommendations still returned

**Mitigation**: 
- Feature imputation (median/mean from historical data)
- Minimum data thresholds (don't compute features if < N events)

**Current state**: Feature engineering returns None if insufficient data, predictions fail on None

### 4. Low Model Confidence

**Scenario**: Model predicts burnout risk = 1, but confidence = 0.55 (< 0.6 threshold).

**What happens**: 
- Prediction returns `(None, 0.55, "Low model confidence (0.55 < 0.6)")`
- Recommendation engine won't generate burnout risk recommendation
- Other feature-based recommendations still generated

**Mitigation**: 
- Lower threshold for warnings (not predictions)
- Return "uncertain" prediction instead of None
- Ensemble multiple models for confidence calibration

**Current state**: Conservative approach (reject low-confidence predictions)

### 5. Feature Engineering Bugs

**Scenario**: Bug in feature computation produces invalid values (negative durations, ratios > 1.0).

**What happens**: 
- Invalid features passed to models → model predictions may be wrong
- Recommendations may trigger incorrectly (e.g., negative context switch rate)

**Mitigation**: 
- Feature validation (assert valid ranges)
- Unit tests for edge cases (empty event lists, single events, malformed data)
- Data quality monitoring (alert on feature distributions outside expected ranges)

**Current state**: Some defensive checks (max duration 8 hours), but not comprehensive

### 6. High Latency on Feature Computation

**Scenario**: User has thousands of events per day, feature computation becomes slow.

**What happens**: 
- `/recommendations` endpoint blocks while computing features
- Request timeout if computation takes >30 seconds (typical FastAPI timeout)
- User gets no recommendations

**Mitigation**: 
- Async feature computation (background jobs)
- Feature caching (compute once per day, cache results)
- Optimize queries (better indexes, batch processing)

**Current state**: Synchronous, blocking computation

### 7. Model Staleness

**Scenario**: User behavior patterns change, but model was trained on old data.

**What happens**: 
- Predictions become less accurate over time
- No automatic retraining
- Degraded recommendations

**Mitigation**: 
- Periodic retraining (weekly/monthly)
- Model performance monitoring (track prediction accuracy vs ground truth)
- A/B testing new models before full rollout

**Current state**: Manual retraining required (no automation)

---

## Scaling to 1 Million Users

### Current Bottlenecks (at 1M users)

**1. Database Write Throughput**
- **Current**: Single PostgreSQL instance, synchronous writes
- **At 1M users**: Assume 10 events/user/day = 10M events/day = ~116 events/sec average, ~500 events/sec peak
- **Problem**: Single database instance can't handle this (typical PostgreSQL ~1000-5000 writes/sec on good hardware, but we have indexes)
- **Breaks first**: Database connection pool exhaustion, write lock contention

**2. Feature Computation**
- **Current**: Synchronous, per-request computation
- **At 1M users**: 1M feature computations per day (one per user per day)
- **Problem**: Computing features requires full table scans (events table grows linearly), becomes O(n) where n = events per user
- **Breaks first**: Request timeouts, feature computation queue backup

**3. Model Inference**
- **Current**: Load model from disk on first request, keep in memory
- **At 1M users**: Assuming 10% of users request recommendations daily = 100K predictions/day
- **Problem**: Model loading is fine (once per server), but predictions are CPU-bound
- **Breaks first**: CPU saturation on single server, slower response times

**4. API Server Capacity**
- **Current**: Single FastAPI instance (single-threaded by default, can use workers)
- **At 1M users**: Peak 500 events/sec + 11K recommendation requests/sec (100K/86400s) = ~11.5K requests/sec peak
- **Problem**: Single server can't handle this (typical Python app ~1000 req/sec)
- **Breaks first**: Request queue overflow, dropped requests

### Scaling Solutions

**Phase 1: Horizontal Scaling (Easiest)**
```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   Load      │────▶│  FastAPI     │────▶│ PostgreSQL  │
│  Balancer   │     │  (3-5 nodes) │     │  (Read      │
└─────────────┘     └──────────────┘     │   Replicas) │
                                          └─────────────┘
                                                 │
                                          ┌──────▼──────┐
                                          │ PostgreSQL  │
                                          │  (Primary)  │
                                          └─────────────┘
```
- **API servers**: Deploy 10-20 FastAPI instances behind load balancer
- **Database**: Primary + read replicas (3-5 replicas for read-heavy workloads)
- **Cost**: ~$500-1000/month (AWS/GCP)
- **Limitation**: Still single write master (event ingestion bottleneck)

**Phase 2: Async Feature Computation**
```
Event Ingestion ──▶ Queue (RabbitMQ/SQS) ──▶ Worker Pool ──▶ Features Table
                                                                    │
Recommendations API ◀──────────────────────────────────────────────┘
```
- **Event ingestion**: Write events, return immediately (async)
- **Feature computation**: Background workers process events → compute features → store in `features` table
- **Recommendations API**: Read pre-computed features from `features` table (fast, no computation)
- **Cost**: Add queue infrastructure + worker instances (~$200-500/month)
- **Benefit**: Decouples ingestion from computation, handles bursts

**Phase 3: Database Partitioning**
```
Events Table (partitioned by user_id or date)
├── events_2024_01 (partition)
├── events_2024_02 (partition)
└── events_2024_03 (partition)
```
- **Partition strategy**: By date (monthly) or by user_id hash (10-100 partitions)
- **Benefit**: Smaller tables per partition, faster queries, parallel processing
- **Cost**: Database configuration change (no infrastructure cost)
- **Complexity**: Requires partition management, cross-partition queries slower

**Phase 4: Caching Layer**
```
Recommendations API ──▶ Redis Cache ──▶ Features Table
                      (features per user-day)
```
- **Cache**: Store computed features in Redis (TTL: 24 hours)
- **Benefit**: Avoids database reads for repeated requests (same user, same day)
- **Cost**: Redis instance (~$50-200/month)
- **Benefit**: Reduces database load by 50-80%

**Phase 5: Model Serving Optimization**
```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│  FastAPI    │────▶│  ML Service  │────▶│   Models    │
│  (Stateless)│     │  (gRPC/HTTP) │     │  (Loaded in │
└─────────────┘     └──────────────┘     │   memory)   │
                                          └─────────────┘
```
- **Separate ML service**: Dedicated service for model inference (TensorFlow Serving, TorchServe, or custom)
- **Benefit**: Independent scaling, model versioning, A/B testing
- **Cost**: Additional service instances (~$200-500/month)
- **Complexity**: Service-to-service communication, model deployment pipeline

### What Breaks First in Production?

**1. Database Connection Pool (Week 1)**
- **Symptom**: "Connection pool exhausted" errors
- **Why**: Default SQLAlchemy pool size (5) too small for concurrent requests
- **Fix**: Increase pool size to 20-50, add connection pooling middleware (PgBouncer)

**2. Feature Computation Timeout (Week 2)**
- **Symptom**: `/recommendations` endpoint returns 504 Gateway Timeout
- **Why**: Users with many events (1000+ events/day) cause feature computation to take >30 seconds
- **Fix**: Move to async feature computation (Phase 2 above)

**3. Event Ingestion Backlog (Week 3)**
- **Symptom**: Events take minutes to appear in database, features stale
- **Why**: Database write lock contention, single write master saturated
- **Fix**: Database read replicas for reads, optimize indexes, batch inserts

**4. Model File Lock Issues (Week 4)**
- **Symptom**: "Cannot load model: file is locked" errors
- **Why**: Multiple processes trying to load same model file simultaneously
- **Fix**: Model loading lock (file lock or distributed lock), or load models at startup

**5. Memory Leaks in Feature Computation (Month 2)**
- **Symptom**: Server memory grows over time, eventually OOM kills
- **Why**: Event objects or DataFrames not garbage collected properly
- **Fix**: Explicit cleanup, use generators instead of loading all events into memory

**6. Feature Distribution Drift (Month 3)**
- **Symptom**: Model predictions become less accurate, recommendations seem off
- **Why**: User behavior patterns changed, model trained on old data
- **Fix**: Retrain models monthly, monitor feature distributions, alert on drift

### Realistic Scaling Timeline

**0-10K users**: Current architecture works fine (single server, single database)

**10K-100K users**: Need horizontal scaling (Phase 1) + connection pool tuning

**100K-500K users**: Need async feature computation (Phase 2) + caching (Phase 4)

**500K-1M users**: Need database partitioning (Phase 3) + dedicated ML service (Phase 5)

**1M+ users**: Need message queue for events, dedicated analytics database (data warehouse), CDN for static assets (if any)

---

## Production Readiness Gaps

### Security
- ❌ No authentication (anyone can submit events for any user_id)
- ❌ No authorization (users can't verify they're accessing their own data)
- ❌ No input sanitization beyond Pydantic validation
- ❌ No rate limiting (DDoS vulnerability)

### Monitoring
- ❌ No logging (print statements only)
- ❌ No metrics (request rate, latency, error rate)
- ❌ No alerting (no notifications on failures)
- ❌ No distributed tracing (can't debug cross-service requests)

### Reliability
- ❌ No retries on transient failures (database timeouts, network errors)
- ❌ No circuit breakers (cascading failure risk)
- ❌ No health checks (can't detect unhealthy services)
- ❌ No graceful shutdown (requests dropped during deployment)

### Data Quality
- ❌ No data validation beyond schema (e.g., no outlier detection)
- ❌ No feature drift monitoring (features change over time)
- ❌ No model performance tracking (no ground truth comparison)
- ❌ No data retention policy (events table grows indefinitely)

### Deployment
- ❌ No CI/CD pipeline (manual deployment)
- ❌ No blue-green or canary deployments (downtime risk)
- ❌ No database migrations (schema changes require manual SQL)
- ❌ No rollback strategy (can't revert bad deployments)

---

## Summary

**What works well**: Clean separation of concerns, explainable models, feature-driven recommendations, defensive programming in feature engineering.

**What needs work**: Security, monitoring, async processing, database optimization, production hardening.

**When to use this architecture**: Small to medium scale (<100K users), internal tools, MVP/prototype phase.

**When to rebuild**: Enterprise scale (>1M users), public-facing API, regulatory requirements (HIPAA, GDPR).

The system is designed for correctness and explainability first, scalability second. It's a solid foundation that can be incrementally improved as scale demands it.

