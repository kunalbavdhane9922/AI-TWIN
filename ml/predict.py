"""
Model Inference and Prediction Module.

This module handles loading trained models and making predictions with
appropriate safeguards and confidence checks.
"""
import pickle
from pathlib import Path
from typing import Dict, Optional, Any, Tuple
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

# Minimum confidence threshold for making predictions
# Below this, we return None or a fallback value
MIN_CONFIDENCE_THRESHOLD = 0.6  # For binary classification probability


class ModelPredictor:
    """
    Loads and uses trained models for prediction with safety checks.
    
    Handles graceful fallbacks when:
    - Models aren't loaded
    - Input features are missing
    - Model confidence is low
    - Insufficient data
    """
    
    def __init__(self, model_storage_path: str = "models"):
        """
        Initialize predictor with model storage path.
        
        Args:
            model_storage_path: Directory where trained models are stored
        """
        self.model_storage_path = Path(model_storage_path)
        self.burnout_model_data = None
        self.productivity_model_data = None
    
    def load_model(self, model_path: str) -> Dict[str, Any]:
        """
        Load a trained model from disk.
        
        Args:
            model_path: Path to saved model file
        
        Returns:
            Dictionary with model and metadata
        """
        with open(model_path, 'rb') as f:
            model_data = pickle.load(f)
        return model_data
    
    def load_latest_burnout_model(self) -> bool:
        """
        Load the most recent burnout model from storage.
        
        Returns:
            True if model loaded successfully, False otherwise
        """
        try:
            burnout_models = list(self.model_storage_path.glob("burnout_model_*.pkl"))
            if not burnout_models:
                return False
            
            # Get most recent by modification time
            latest_model = max(burnout_models, key=lambda p: p.stat().st_mtime)
            self.burnout_model_data = self.load_model(str(latest_model))
            return True
        except Exception as e:
            # Log error in production
            print(f"Error loading burnout model: {e}")
            return False
    
    def load_latest_productivity_model(self) -> bool:
        """
        Load the most recent productivity model from storage.
        
        Returns:
            True if model loaded successfully, False otherwise
        """
        try:
            productivity_models = list(self.model_storage_path.glob("productivity_model_*.pkl"))
            if not productivity_models:
                return False
            
            # Get most recent by modification time
            latest_model = max(productivity_models, key=lambda p: p.stat().st_mtime)
            self.productivity_model_data = self.load_model(str(latest_model))
            return True
        except Exception as e:
            # Log error in production
            print(f"Error loading productivity model: {e}")
            return False
    
    def predict_burnout_risk(
        self,
        features: Dict[str, float]
    ) -> Tuple[Optional[int], Optional[float], Optional[str]]:
        """
        Predict burnout risk for given features.
        
        Args:
            features: Dictionary of feature name -> value
        
        Returns:
            Tuple of (prediction, confidence, error_message)
            - prediction: 0 (not at risk) or 1 (at risk), None if cannot predict
            - confidence: Probability of prediction (0-1), None if cannot predict
            - error_message: Error description if prediction failed, None if success
        """
        # Check if model is loaded
        if self.burnout_model_data is None:
            if not self.load_latest_burnout_model():
                return None, None, "Burnout model not available"
        
        try:
            model_data = self.burnout_model_data
            model = model_data['model']
            feature_names = model_data['feature_names']
            scaler = model_data.get('scaler')
            
            # Prepare feature vector
            feature_vector = np.array([[features.get(name, np.nan) for name in feature_names]])
            
            # Check for missing features
            if np.isnan(feature_vector).any():
                missing_features = [
                    name for name, val in zip(feature_names, feature_vector[0])
                    if np.isnan(val)
                ]
                return None, None, f"Missing required features: {missing_features}"
            
            # Scale if scaler available (for Logistic Regression)
            if scaler is not None:
                feature_vector = scaler.transform(feature_vector)
            
            # Predict
            prediction = model.predict(feature_vector)[0]
            probabilities = model.predict_proba(feature_vector)[0]
            
            # Confidence is the probability of the predicted class
            confidence = float(max(probabilities))
            
            # Safety check: if confidence is too low, don't trust the prediction
            if confidence < MIN_CONFIDENCE_THRESHOLD:
                return None, confidence, f"Low model confidence ({confidence:.2f} < {MIN_CONFIDENCE_THRESHOLD})"
            
            return int(prediction), confidence, None
        
        except Exception as e:
            return None, None, f"Prediction error: {str(e)}"
    
    def predict_productivity_score(
        self,
        features: Dict[str, float]
    ) -> Tuple[Optional[float], Optional[str]]:
        """
        Predict productivity score for given features.
        
        Args:
            features: Dictionary of feature name -> value
        
        Returns:
            Tuple of (prediction, error_message)
            - prediction: Productivity score, None if cannot predict
            - error_message: Error description if prediction failed, None if success
        """
        # Check if model is loaded
        if self.productivity_model_data is None:
            if not self.load_latest_productivity_model():
                return None, "Productivity model not available"
        
        try:
            model_data = self.productivity_model_data
            model = model_data['model']
            feature_names = model_data['feature_names']
            
            # Prepare feature vector
            feature_vector = np.array([[features.get(name, np.nan) for name in feature_names]])
            
            # Check for missing features
            if np.isnan(feature_vector).any():
                missing_features = [
                    name for name, val in zip(feature_names, feature_vector[0])
                    if np.isnan(val)
                ]
                return None, f"Missing required features: {missing_features}"
            
            # Predict (regression models don't need scaling typically)
            prediction = model.predict(feature_vector)[0]
            
            # For regression, we could check prediction bounds if we know expected range
            # For now, return the prediction as-is
            
            return float(prediction), None
        
        except Exception as e:
            return None, f"Prediction error: {str(e)}"
    
    def get_feature_importance(self, model_type: str = 'burnout') -> Optional[Dict[str, float]]:
        """
        Get feature importance from loaded model.
        
        Args:
            model_type: 'burnout' or 'productivity'
        
        Returns:
            Dictionary of feature name -> importance score, or None if not available
        """
        if model_type == 'burnout':
            model_data = self.burnout_model_data
        elif model_type == 'productivity':
            model_data = self.productivity_model_data
        else:
            return None
        
        if model_data is None:
            return None
        
        model = model_data['model']
        
        if hasattr(model, 'feature_importances_'):
            feature_names = model_data['feature_names']
            return dict(zip(feature_names, model.feature_importances_))
        
        return None

