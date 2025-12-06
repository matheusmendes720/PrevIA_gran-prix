"""
Machine Learning Predictive Analytics
Predictive models for coverage, maintenance, and optimization
"""

import logging
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)

# Optional ML imports
try:
    from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import StandardScaler
    from sklearn.metrics import mean_squared_error, r2_score
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False
    logger.warning("scikit-learn not available - ML features will be limited")


class PredictiveAnalytics:
    """Machine Learning predictive analytics for tower locations"""
    
    def __init__(self, towers_df: pd.DataFrame):
        self.df = towers_df.copy()
        self.models = {}
        self.scalers = {}
    
    def predict_coverage_demand(self, future_days: int = 30) -> pd.DataFrame:
        """Predict future coverage demand"""
        if not ML_AVAILABLE:
            logger.warning("ML not available - using statistical prediction")
            return self._statistical_coverage_prediction(future_days)
        
        logger.info(f"Predicting coverage demand for next {future_days} days...")
        
        # Feature engineering
        features = self._engineer_coverage_features()
        
        if len(features) < 10:
            logger.warning("Insufficient data for ML prediction - using statistical method")
            return self._statistical_coverage_prediction(future_days)
        
        # Prepare data
        X = features.drop(columns=['coverage_score'], errors='ignore')
        y = features.get('coverage_score', features.get('priority', 0))
        
        # Train model
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        model = GradientBoostingRegressor(n_estimators=100, random_state=42)
        model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = model.predict(X_test)
        r2 = r2_score(y_test, y_pred)
        mse = mean_squared_error(y_test, y_pred)
        
        logger.info(f"Model R² Score: {r2:.3f}, MSE: {mse:.3f}")
        
        # Predict future
        future_predictions = model.predict(X)
        self.df['predicted_coverage_demand'] = future_predictions
        
        self.models['coverage_demand'] = model
        
        return self.df
    
    def _engineer_coverage_features(self) -> pd.DataFrame:
        """Engineer features for coverage prediction"""
        features = self.df.copy()
        
        # Geographic features
        if 'latitude' in features.columns and 'longitude' in features.columns:
            features['lat_lon_product'] = features['latitude'] * features['longitude']
            features['distance_from_center'] = np.sqrt(
                (features['latitude'] - features['latitude'].mean())**2 +
                (features['longitude'] - features['longitude'].mean())**2
            )
        
        # Categorical encoding
        if 'region' in features.columns:
            features = pd.get_dummies(features, columns=['region'], prefix='region')
        if 'state_code' in features.columns:
            features = pd.get_dummies(features, columns=['state_code'], prefix='state')
        
        # Numeric features
        numeric_cols = features.select_dtypes(include=[np.number]).columns
        features = features[numeric_cols].fillna(0)
        
        return features
    
    def _statistical_coverage_prediction(self, future_days: int) -> pd.DataFrame:
        """Statistical prediction fallback"""
        logger.info("Using statistical prediction method...")
        
        # Simple trend-based prediction
        if 'priority' in self.df.columns:
            self.df['predicted_coverage_demand'] = self.df['priority'] * (1 + future_days / 365)
        else:
            self.df['predicted_coverage_demand'] = 50  # Default
        
        return self.df
    
    def predict_maintenance_needs(self) -> pd.DataFrame:
        """Predict maintenance needs"""
        logger.info("Predicting maintenance needs...")
        
        # Feature engineering for maintenance
        features = self._engineer_maintenance_features()
        
        if ML_AVAILABLE and len(features) > 10:
            # Train maintenance prediction model
            X = features.drop(columns=['maintenance_priority'], errors='ignore')
            y = features.get('maintenance_priority', 
                           features.get('priority', 0) if 'priority' in features.columns else 0)
            
            if isinstance(y, pd.Series) and y.nunique() > 1:
                model = RandomForestRegressor(n_estimators=50, random_state=42)
                model.fit(X.fillna(0), y.fillna(0))
                
                predictions = model.predict(X.fillna(0))
                self.df['predicted_maintenance_priority'] = predictions
                self.models['maintenance'] = model
            else:
                self.df['predicted_maintenance_priority'] = self.df.get('priority', 50)
        else:
            # Statistical fallback
            if 'priority' in self.df.columns:
                self.df['predicted_maintenance_priority'] = self.df['priority']
            else:
                self.df['predicted_maintenance_priority'] = 50
        
        return self.df
    
    def _engineer_maintenance_features(self) -> pd.DataFrame:
        """Engineer features for maintenance prediction"""
        features = self.df.copy()
        
        # Age-based features (if available)
        if 'installation_date' in features.columns:
            features['tower_age_days'] = (
                pd.to_datetime('now') - pd.to_datetime(features['installation_date'])
            ).dt.days
        
        # Usage-based features
        if 'uptime_percent' in features.columns:
            features['downtime_risk'] = 100 - features['uptime_percent']
        
        # Geographic risk
        if 'latitude' in features.columns:
            features['geographic_risk'] = np.abs(features['latitude'] - features['latitude'].mean())
        
        return features
    
    def optimize_tower_placement(self, target_coverage: float = 95.0) -> pd.DataFrame:
        """Optimize tower placement for maximum coverage"""
        logger.info(f"Optimizing tower placement for {target_coverage}% coverage...")
        
        # Calculate current coverage
        if 'coverage_score' not in self.df.columns:
            self.df['coverage_score'] = 50  # Default
        
        current_coverage = self.df['coverage_score'].mean()
        
        # Identify gaps
        gaps = self.df[self.df['coverage_score'] < target_coverage]
        
        # Suggest improvements
        self.df['optimization_priority'] = 0
        self.df.loc[gaps.index, 'optimization_priority'] = (
            target_coverage - gaps['coverage_score']
        ) * 10
        
        logger.info(f"Current coverage: {current_coverage:.1f}%")
        logger.info(f"Towers needing optimization: {len(gaps)}")
        
        return self.df
    
    def generate_ml_insights(self) -> Dict:
        """Generate ML-based insights"""
        insights = {
            'timestamp': datetime.now().isoformat(),
            'models_trained': list(self.models.keys()),
            'predictions_available': [
                'predicted_coverage_demand' if 'predicted_coverage_demand' in self.df.columns else None,
                'predicted_maintenance_priority' if 'predicted_maintenance_priority' in self.df.columns else None,
                'optimization_priority' if 'optimization_priority' in self.df.columns else None,
            ],
            'ml_available': ML_AVAILABLE,
        }
        
        # Add prediction statistics
        if 'predicted_coverage_demand' in self.df.columns:
            insights['coverage_demand_stats'] = {
                'mean': float(self.df['predicted_coverage_demand'].mean()),
                'std': float(self.df['predicted_coverage_demand'].std()),
                'min': float(self.df['predicted_coverage_demand'].min()),
                'max': float(self.df['predicted_coverage_demand'].max()),
            }
        
        return insights

