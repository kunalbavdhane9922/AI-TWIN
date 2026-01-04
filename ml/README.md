# ML Models Module

This module implements explainable machine learning models for burnout risk prediction and productivity score prediction.

## Models

### Burnout Risk Prediction (Binary Classification)
- **Target**: `burnout_risk` (0 = not at risk, 1 = at risk)
- **Algorithms**: Logistic Regression or Random Forest Classifier
- **Metrics**: Precision, Recall, F1 Score, ROC-AUC
- **Output**: Prediction (0/1) and confidence score (0-1)

### Productivity Score Prediction (Regression)
- **Target**: `productivity_score` (continuous value, e.g., 0-100)
- **Algorithms**: Random Forest Regressor or Linear Regression
- **Metrics**: RMSE, MAE, R² Score
- **Output**: Continuous productivity score

## Usage

### Training Models

1. **Prepare Training Data**

   Create a CSV file with features and targets:
   ```csv
   focus_duration_avg,context_switch_rate,late_night_work_ratio,session_fragmentation_score,burnout_risk,productivity_score
   45.2,3.1,0.15,0.35,0,78.5
   12.8,8.5,0.65,0.82,1,45.2
   ...
   ```

2. **Train Models**

   ```bash
   python -m ml.train --features_csv data/training_data.csv --version v1.0.0
   ```

   Options:
   - `--features_csv`: Path to CSV with features and targets
   - `--version`: Model version tag (optional, defaults to timestamp)
   - `--model_storage`: Directory for saved models (default: `models/`)
   - `--test_size`: Validation set fraction (default: 0.2)

3. **Models are saved to**:
   - `models/burnout_model_{version}.pkl`
   - `models/productivity_model_{version}.pkl`
   - `models/training_metrics_{version}.json`

### Making Predictions

```python
from ml.predict import ModelPredictor

# Initialize predictor
predictor = ModelPredictor(model_storage_path='models')

# Load latest models
predictor.load_latest_burnout_model()
predictor.load_latest_productivity_model()

# Features dictionary (must match training features)
features = {
    'focus_duration_avg': 35.5,
    'context_switch_rate': 4.2,
    'late_night_work_ratio': 0.25,
    'session_fragmentation_score': 0.45
}

# Predict burnout risk
prediction, confidence, error = predictor.predict_burnout_risk(features)
if error:
    print(f"Error: {error}")
else:
    print(f"Burnout Risk: {prediction} (confidence: {confidence:.2f})")

# Predict productivity score
score, error = predictor.predict_productivity_score(features)
if error:
    print(f"Error: {error}")
else:
    print(f"Productivity Score: {score:.2f}")
```

## Safety Features

### Minimum Data Thresholds
- **Training**: Requires at least 50 samples
- **Binary Classification**: Requires at least 10 positive cases
- **Regression**: Requires sufficient target variance

### Confidence Thresholds
- **Burnout predictions**: Requires confidence ≥ 0.6
- **Low confidence**: Returns `None` with error message
- **Missing features**: Returns `None` with list of missing features

### Graceful Fallbacks
- Returns `None` if model not loaded
- Returns `None` if features missing
- Returns `None` if confidence too low
- All errors include descriptive messages

## Model Versioning

Models are versioned by:
- **Explicit version tag**: `--version v1.0.0`
- **Timestamp**: Automatically used if version not provided

Latest models are loaded by modification time (most recent first).

## Feature Importance

Both models output feature importance scores:

- **Random Forest**: Uses built-in `feature_importances_`
- **Logistic Regression**: Uses absolute coefficient values

View feature importance in training metrics JSON or via:
```python
importance = predictor.get_feature_importance(model_type='burnout')
print(importance)
```

## Explainability

All models are explainable:

1. **Feature Importance**: Shows which features drive predictions
2. **Linear Models**: Coefficients directly interpretable
3. **Random Forest**: Decision paths can be extracted (future enhancement)

This explainability is critical for:
- User trust (explaining recommendations)
- Debugging model failures
- Regulatory compliance
- Continuous improvement

## Requirements

- scikit-learn
- pandas
- numpy

See main project requirements.txt for full dependencies.

