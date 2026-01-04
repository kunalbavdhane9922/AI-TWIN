"""
Model Training Script.

This script orchestrates the training of burnout risk and productivity models.
It expects labeled training data (features + targets) and outputs trained models
with versioning and metrics logging.

Usage:
    python -m ml.train --features_csv data/training_features.csv --version v1.0.0
"""
import argparse
import json
import pandas as pd
from pathlib import Path
from ml.models import ModelTrainer

# Expected feature columns (should match ml/features.py output)
EXPECTED_FEATURES = [
    'focus_duration_avg',
    'context_switch_rate',
    'late_night_work_ratio',
    'session_fragmentation_score'
]


def load_training_data(csv_path: str) -> pd.DataFrame:
    """
    Load training data from CSV.
    
    Expected columns:
    - All features from EXPECTED_FEATURES
    - burnout_risk (0 or 1)
    - productivity_score (float)
    """
    df = pd.read_csv(csv_path)
    
    # Validate required columns
    missing_features = [f for f in EXPECTED_FEATURES if f not in df.columns]
    if missing_features:
        raise ValueError(f"Missing required features: {missing_features}")
    
    # Check for target columns (at least one required)
    has_burnout_target = 'burnout_risk' in df.columns
    has_productivity_target = 'productivity_score' in df.columns
    
    if not (has_burnout_target or has_productivity_target):
        raise ValueError("Must have at least one target: 'burnout_risk' or 'productivity_score'")
    
    return df


def main():
    parser = argparse.ArgumentParser(description='Train burnout and productivity models')
    parser.add_argument('--features_csv', type=str, required=True,
                       help='Path to CSV file with features and targets')
    parser.add_argument('--version', type=str, default=None,
                       help='Model version tag (e.g., v1.0.0). If not provided, uses timestamp')
    parser.add_argument('--model_storage', type=str, default='models',
                       help='Directory to store trained models')
    parser.add_argument('--test_size', type=float, default=0.2,
                       help='Fraction of data for validation (default: 0.2)')
    
    args = parser.parse_args()
    
    # Load data
    print(f"Loading training data from {args.features_csv}...")
    df = load_training_data(args.features_csv)
    print(f"Loaded {len(df)} samples")
    
    # Initialize trainer
    trainer = ModelTrainer(model_storage_path=args.model_storage)
    
    # Train burnout model if target exists
    if 'burnout_risk' in df.columns:
        print("\nTraining burnout risk model...")
        try:
            burnout_metrics = trainer.train_burnout_model(df, test_size=args.test_size)
            print(f"Burnout Model Metrics:")
            print(f"  Precision: {burnout_metrics['precision']:.3f}")
            print(f"  Recall: {burnout_metrics['recall']:.3f}")
            print(f"  F1 Score: {burnout_metrics['f1_score']:.3f}")
            if burnout_metrics['roc_auc']:
                print(f"  ROC-AUC: {burnout_metrics['roc_auc']:.3f}")
            print(f"\nTop Feature Importances:")
            sorted_features = sorted(
                burnout_metrics['feature_importance'].items(),
                key=lambda x: x[1],
                reverse=True
            )
            for feature, importance in sorted_features[:5]:
                print(f"  {feature}: {importance:.4f}")
        except ValueError as e:
            print(f"Error training burnout model: {e}")
    
    # Train productivity model if target exists
    if 'productivity_score' in df.columns:
        print("\nTraining productivity score model...")
        try:
            productivity_metrics = trainer.train_productivity_model(df, test_size=args.test_size)
            print(f"Productivity Model Metrics:")
            print(f"  RMSE: {productivity_metrics['rmse']:.3f}")
            print(f"  MAE: {productivity_metrics['mae']:.3f}")
            print(f"  R² Score: {productivity_metrics['r2_score']:.3f}")
            print(f"\nTop Feature Importances:")
            sorted_features = sorted(
                productivity_metrics['feature_importance'].items(),
                key=lambda x: x[1],
                reverse=True
            )
            for feature, importance in sorted_features[:5]:
                print(f"  {feature}: {importance:.4f}")
        except ValueError as e:
            print(f"Error training productivity model: {e}")
    
    # Save models
    print(f"\nSaving models with version: {args.version or 'timestamp'}...")
    saved_paths = trainer.save_models(version=args.version)
    print(f"Models saved:")
    for model_type, path in saved_paths.items():
        print(f"  {model_type}: {path}")
    
    # Save metrics to JSON
    metrics_path = Path(args.model_storage) / f"training_metrics_{args.version or 'latest'}.json"
    all_metrics = {
        'burnout': burnout_metrics if 'burnout_risk' in df.columns else None,
        'productivity': productivity_metrics if 'productivity_score' in df.columns else None,
        'version': args.version,
        'training_samples': len(df)
    }
    with open(metrics_path, 'w') as f:
        json.dump(all_metrics, f, indent=2, default=str)
    print(f"\nMetrics saved to: {metrics_path}")


if __name__ == '__main__':
    main()

