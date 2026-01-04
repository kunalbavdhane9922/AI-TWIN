"""
ML Model Training for Burnout Risk and Productivity Prediction.

This module implements explainable models for:
1. Burnout Risk Prediction (binary classification)
2. Productivity Score Prediction (regression)

Why Explainability Matters (Interview/Critical Context):

In a production system that gives health and productivity recommendations,
users MUST understand WHY they're getting specific feedback. Unlike e-commerce
recommendations or ad targeting where black-box models are acceptable, health
and productivity tools require transparency because:

1. User Trust: Users need to see the reasoning behind burnout warnings.
   "Your model says I'm at risk" is useless. "You've worked past 10 PM 80%
   of nights this week, and your focus sessions average 8 minutes" is actionable.

2. Legal/Ethical: If we recommend someone take a break or see a doctor based
   on model predictions, we need to justify that recommendation. Black-box
   models can't provide this justification.

3. Debugging: When models fail (false positives/negatives), explainable models
   let us see which features drove the wrong decision. We can then improve
   features or add new ones.

4. Regulatory Compliance: Health-adjacent apps may face scrutiny. Being able
   to explain model decisions is crucial for compliance.

5. Continuous Improvement: Feature importance scores tell us what actually
   matters. If "late_night_work_ratio" has 10x more importance than
   "context_switch_rate", we learn that sleep patterns matter more than
   task switching - actionable domain insight.

6. User Adoption: Users ignore recommendations they don't understand.
   Explainable models let us show "Here's what's causing your burnout risk"
   instead of just "Risk: 0.73".

We use Logistic Regression (fully linear, fully explainable) and Random Forest
(provides feature importance and can show decision paths) specifically because
they are interpretable, not because they're the most accurate possible models.
"""
import pickle
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    precision_score, recall_score, f1_score, roc_auc_score,
    mean_squared_error, r2_score, mean_absolute_error,
    classification_report
)

# Minimum data requirements for model training
MIN_TRAINING_SAMPLES = 50  # Need at least 50 samples to train a reliable model
MIN_POSITIVE_SAMPLES = 10  # For binary classification, need at least 10 positive cases


class ModelTrainer:
    """
    Trains and manages explainable ML models for productivity analysis.
    
    Handles both classification (burnout risk) and regression (productivity score)
    with proper validation, metrics logging, and model versioning.
    """
    
    def __init__(self, model_storage_path: str = "models"):
        """
        Initialize trainer with storage path for model versioning.
        
        Args:
            model_storage_path: Directory where trained models will be stored
        """
        self.model_storage_path = Path(model_storage_path)
        self.model_storage_path.mkdir(exist_ok=True)
        
        # Standard scaler for feature normalization
        # Logistic Regression benefits from scaled features
        self.scaler = StandardScaler()
        
        # Model storage
        self.burnout_model = None
        self.productivity_model = None
        self.feature_names = None
    
    def prepare_features(self, features_df: pd.DataFrame) -> Tuple[np.ndarray, List[str]]:
        """
        Prepare features for training: handle missing values and normalize.
        
        Args:
            features_df: DataFrame with feature columns and optional target columns
        
        Returns:
            Tuple of (feature array, feature names)
        """
        # Extract feature columns (exclude target columns if present)
        target_cols = ['burnout_risk', 'productivity_score']
        feature_cols = [col for col in features_df.columns if col not in target_cols]
        
        X = features_df[feature_cols].copy()
        self.feature_names = feature_cols
        
        # Handle missing values: fill with median (defensive approach)
        # In production, might want more sophisticated imputation
        X = X.fillna(X.median())
        
        return X.values, feature_cols
    
    def train_burnout_model(
        self,
        features_df: pd.DataFrame,
        target_col: str = 'burnout_risk',
        test_size: float = 0.2,
        random_state: int = 42,
        use_random_forest: bool = True
    ) -> Dict[str, Any]:
        """
        Train burnout risk prediction model (binary classification).
        
        Burnout risk is binary: 1 = at risk, 0 = not at risk.
        Uses both Logistic Regression and Random Forest, returns the better one.
        
        Args:
            features_df: DataFrame with features and burnout_risk column (0 or 1)
            target_col: Name of target column
            test_size: Fraction of data to use for validation
            random_state: Random seed for reproducibility
            use_random_forest: If True, use Random Forest; else use Logistic Regression
        
        Returns:
            Dictionary with model metrics and metadata
        
        Raises:
            ValueError: If insufficient training data
        """
        # Validate data availability
        if len(features_df) < MIN_TRAINING_SAMPLES:
            raise ValueError(
                f"Insufficient data for training. Need at least {MIN_TRAINING_SAMPLES} "
                f"samples, got {len(features_df)}"
            )
        
        # Check for positive cases (burnout risk = 1)
        positive_count = features_df[target_col].sum()
        if positive_count < MIN_POSITIVE_SAMPLES:
            raise ValueError(
                f"Insufficient positive cases. Need at least {MIN_POSITIVE_SAMPLES} "
                f"positive samples, got {positive_count}"
            )
        
        # Prepare features
        X, feature_names = self.prepare_features(features_df)
        y = features_df[target_col].values
        
        # Train/validation split
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        # Train models
        if use_random_forest:
            # Random Forest doesn't need feature scaling
            X_train_scaled = None
            X_val_scaled = None
            # Random Forest: robust, handles non-linear relationships, provides feature importance
            model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,  # Limit depth to avoid overfitting and maintain interpretability
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=random_state,
                class_weight='balanced'  # Handle class imbalance
            )
            model.fit(X_train, y_train)
            X_val_for_pred = X_val  # RF doesn't need scaling
        else:
            # Logistic Regression: fully linear, fully interpretable, fast
            # Scale features for Logistic Regression
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_val_scaled = self.scaler.transform(X_val)
            model = LogisticRegression(
                max_iter=1000,
                random_state=random_state,
                class_weight='balanced'  # Handle class imbalance
            )
            model.fit(X_train_scaled, y_train)
            X_val_for_pred = X_val_scaled
        
        # Predictions
        y_pred = model.predict(X_val_for_pred)
        y_pred_proba = model.predict_proba(X_val_for_pred)[:, 1]  # Probability of class 1
        
        # Compute metrics
        precision = precision_score(y_val, y_pred, zero_division=0)
        recall = recall_score(y_val, y_pred, zero_division=0)
        f1 = f1_score(y_val, y_pred, zero_division=0)
        
        # ROC-AUC (only if we have both classes in validation set)
        try:
            roc_auc = roc_auc_score(y_val, y_pred_proba)
        except ValueError:
            roc_auc = None  # Can't compute if only one class in validation set
        
        # Feature importance
        if hasattr(model, 'feature_importances_'):
            # Random Forest
            feature_importance = dict(zip(feature_names, model.feature_importances_))
        else:
            # Logistic Regression: use absolute coefficients as importance
            feature_importance = dict(zip(feature_names, np.abs(model.coef_[0])))
        
        # Store model and scaler (only if Logistic Regression was used)
        self.burnout_model = model
        self.burnout_scaler = self.scaler if not use_random_forest else None
        
        # Create metrics report
        metrics = {
            'model_type': 'RandomForestClassifier' if use_random_forest else 'LogisticRegression',
            'precision': float(precision),
            'recall': float(recall),
            'f1_score': float(f1),
            'roc_auc': float(roc_auc) if roc_auc is not None else None,
            'feature_importance': feature_importance,
            'training_samples': len(X_train),
            'validation_samples': len(X_val),
            'positive_samples_train': int(y_train.sum()),
            'positive_samples_val': int(y_val.sum()),
            'classification_report': classification_report(y_val, y_pred, output_dict=True)
        }
        
        return metrics
    
    def train_productivity_model(
        self,
        features_df: pd.DataFrame,
        target_col: str = 'productivity_score',
        test_size: float = 0.2,
        random_state: int = 42,
        use_random_forest: bool = True
    ) -> Dict[str, Any]:
        """
        Train productivity score prediction model (regression).
        
        Productivity score is a continuous value (e.g., 0-100 scale).
        Uses Random Forest Regressor for non-linear relationships.
        
        Args:
            features_df: DataFrame with features and productivity_score column
            target_col: Name of target column
            test_size: Fraction of data to use for validation
            random_state: Random seed for reproducibility
            use_random_forest: If True, use Random Forest; else use Linear Regression
        
        Returns:
            Dictionary with model metrics and metadata
        
        Raises:
            ValueError: If insufficient training data
        """
        # Validate data availability
        if len(features_df) < MIN_TRAINING_SAMPLES:
            raise ValueError(
                f"Insufficient data for training. Need at least {MIN_TRAINING_SAMPLES} "
                f"samples, got {len(features_df)}"
            )
        
        # Prepare features
        X, feature_names = self.prepare_features(features_df)
        y = features_df[target_col].values
        
        # Check for reasonable target distribution
        if np.std(y) < 0.01:  # Very low variance
            raise ValueError("Target variable has too little variance for meaningful regression")
        
        # Train/validation split
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=test_size, random_state=random_state
        )
        
        # Train model (Random Forest for regression)
        if use_random_forest:
            model = RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=random_state
            )
            model.fit(X_train, y_train)
        else:
            # For comparison, could use Linear Regression
            from sklearn.linear_model import LinearRegression
            model = LinearRegression()
            model.fit(X_train, y_train)
        
        # Predictions
        y_pred = model.predict(X_val)
        
        # Compute metrics
        rmse = np.sqrt(mean_squared_error(y_val, y_pred))
        mae = mean_absolute_error(y_val, y_pred)
        r2 = r2_score(y_val, y_pred)
        
        # Feature importance
        if hasattr(model, 'feature_importances_'):
            feature_importance = dict(zip(feature_names, model.feature_importances_))
        else:
            # Linear Regression: use absolute coefficients
            feature_importance = dict(zip(feature_names, np.abs(model.coef_)))
        
        # Store model
        self.productivity_model = model
        
        # Create metrics report
        metrics = {
            'model_type': 'RandomForestRegressor' if use_random_forest else 'LinearRegression',
            'rmse': float(rmse),
            'mae': float(mae),
            'r2_score': float(r2),
            'feature_importance': feature_importance,
            'training_samples': len(X_train),
            'validation_samples': len(X_val),
            'target_mean': float(np.mean(y)),
            'target_std': float(np.std(y))
        }
        
        return metrics
    
    def save_models(self, version: str = None) -> Dict[str, str]:
        """
        Save trained models to disk with versioning.
        
        Models are saved with timestamps and version tags for tracking.
        
        Args:
            version: Optional version tag (e.g., "v1.0.0"). If None, uses timestamp.
        
        Returns:
            Dictionary with paths to saved models
        """
        if version is None:
            version = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        saved_paths = {}
        
        # Save burnout model
        if self.burnout_model is not None:
            burnout_path = self.model_storage_path / f"burnout_model_{version}.pkl"
            with open(burnout_path, 'wb') as f:
                pickle.dump({
                    'model': self.burnout_model,
                    'scaler': getattr(self, 'burnout_scaler', None),
                    'feature_names': self.feature_names,
                    'version': version,
                    'created_at': datetime.now().isoformat()
                }, f)
            saved_paths['burnout'] = str(burnout_path)
        
        # Save productivity model
        if self.productivity_model is not None:
            productivity_path = self.model_storage_path / f"productivity_model_{version}.pkl"
            with open(productivity_path, 'wb') as f:
                pickle.dump({
                    'model': self.productivity_model,
                    'feature_names': self.feature_names,
                    'version': version,
                    'created_at': datetime.now().isoformat()
                }, f)
            saved_paths['productivity'] = str(productivity_path)
        
        return saved_paths

