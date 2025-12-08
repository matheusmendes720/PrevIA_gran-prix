"""
Phase 1: MVP - Process Critical Datasets
Process 5 critical datasets, basic feature engineering, train base models
"""
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import date, datetime, timedelta
import pandas as pd
import numpy as np
import json

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from backend.config.logging_config import get_logger

# Import classes directly to avoid circular imports
import importlib
ProphetModel = importlib.import_module('backend.services.ml_models.prophet_model').ProphetModel
ARIMAModel = importlib.import_module('backend.services.ml_models.arima_model').ARIMAModel
ReorderPointCalculator = importlib.import_module('backend.algorithms.reorder_point_calculator').ReorderPointCalculator
SafetyStockCalculator = importlib.import_module('backend.algorithms.safety_stock_calculator').SafetyStockCalculator

logger = get_logger('ml_market_intelligence.phase_1_mvp')


class Phase1MVP:
    """
    Phase 1: MVP processing of critical datasets
    """
    
    def __init__(self):
        """Initialize Phase 1 MVP"""
        self.project_root = project_root
        self.output_dir = project_root / 'data' / 'ml_market_intelligence' / 'phase_1_mvp'
        self.mvp_datasets = {
            'zenodo_broadband_brazil': {
                'path': 'data/processed/zenodo_broadband_brazil_preprocessed.csv',
                'date_column': None,  # Will detect
                'value_column': 'quantity',
                'type': 'qos_maintenance'
            },
            'brazilian_operators_structured': {
                'path': 'data/processed/brazilian_operators_structured_preprocessed.csv',
                'date_column': 'date',
                'value_column': 'quantity',
                'type': 'market_dynamics'
            },
            'brazilian_demand_factors': {
                'path': 'data/raw/brazilian_demand_factors/brazilian_demand_factors_structured.csv',
                'date_column': 'date',
                'value_column': None,  # Multiple columns
                'type': 'external_factors'
            },
            'kaggle_equipment_failure': {
                'path': 'data/processed/kaggle_equipment_failure_preprocessed.csv',
                'date_column': None,
                'value_column': 'quantity',
                'type': 'failure_prediction'
            },
            'unified_dataset': {
                'path': 'data/processed/unified_dataset_with_factors.csv',
                'date_column': 'date',
                'value_column': 'quantity',
                'type': 'unified'
            }
        }
        
    def load_dataset(self, dataset_name: str) -> Optional[pd.DataFrame]:
        """
        Load dataset from file
        
        Args:
            dataset_name: Name of dataset to load
            
        Returns:
            DataFrame with loaded data or None if failed
        """
        if dataset_name not in self.mvp_datasets:
            logger.error(f"Unknown dataset: {dataset_name}")
            return None
        
        config = self.mvp_datasets[dataset_name]
        file_path = self.project_root / config['path']
        
        if not file_path.exists():
            logger.warning(f"Dataset file not found: {file_path}")
            return None
        
        try:
            logger.info(f"Loading {dataset_name} from {file_path}")
            df = pd.read_csv(file_path, low_memory=False)
            logger.info(f"Loaded {len(df)} rows, {len(df.columns)} columns")
            return df
        except Exception as e:
            logger.error(f"Error loading {dataset_name}: {e}")
            return None
    
    def preprocess_dataset(self, df: pd.DataFrame, dataset_name: str) -> pd.DataFrame:
        """
        Preprocess dataset for ML
        
        Args:
            df: Raw DataFrame
            dataset_name: Name of dataset
            
        Returns:
            Preprocessed DataFrame
        """
        config = self.mvp_datasets[dataset_name]
        df = df.copy()
        
        # Convert date column if exists
        if config['date_column'] and config['date_column'] in df.columns:
            df[config['date_column']] = pd.to_datetime(df[config['date_column']], errors='coerce')
            df = df.sort_values(config['date_column'])
        
        # Handle value column
        if config['value_column'] and config['value_column'] in df.columns:
            # Ensure numeric
            df[config['value_column']] = pd.to_numeric(df[config['value_column']], errors='coerce')
            # Remove negative values
            df[config['value_column']] = df[config['value_column']].clip(lower=0)
        
        # Remove rows with missing critical data
        if config['value_column']:
            df = df.dropna(subset=[config['value_column']])
        
        logger.info(f"Preprocessed {dataset_name}: {len(df)} rows after cleaning")
        return df
    
    def extract_basic_features(self, df: pd.DataFrame, dataset_name: str) -> pd.DataFrame:
        """
        Extract basic features from dataset
        
        Args:
            df: Preprocessed DataFrame
            dataset_name: Name of dataset
            
        Returns:
            DataFrame with features added
        """
        config = self.mvp_datasets[dataset_name]
        df = df.copy()
        
        # Basic temporal features if date column exists
        if config['date_column'] and config['date_column'] in df.columns:
            df['year'] = df[config['date_column']].dt.year
            df['month'] = df[config['date_column']].dt.month
            df['day'] = df[config['date_column']].dt.day
            df['day_of_week'] = df[config['date_column']].dt.dayofweek
            df['is_weekend'] = df['day_of_week'].isin([5, 6]).astype(int)
        
        # Statistical features if value column exists
        if config['value_column'] and config['value_column'] in df.columns:
            value_col = config['value_column']
            # Rolling statistics
            if len(df) > 7:
                df[f'{value_col}_ma7'] = df[value_col].rolling(window=7, min_periods=1).mean()
                df[f'{value_col}_std7'] = df[value_col].rolling(window=7, min_periods=1).std()
            
            if len(df) > 30:
                df[f'{value_col}_ma30'] = df[value_col].rolling(window=30, min_periods=1).mean()
        
        logger.info(f"Extracted basic features for {dataset_name}")
        return df
    
    def train_prophet_model(self, df: pd.DataFrame, dataset_name: str) -> Dict[str, Any]:
        """
        Train Prophet model on dataset
        
        Args:
            df: Preprocessed DataFrame
            dataset_name: Name of dataset
            
        Returns:
            Dictionary with training results
        """
        config = self.mvp_datasets[dataset_name]
        
        if not config['date_column'] or config['date_column'] not in df.columns:
            logger.warning(f"Cannot train Prophet for {dataset_name}: no date column")
            return {'status': 'SKIPPED', 'reason': 'no_date_column'}
        
        if not config['value_column'] or config['value_column'] not in df.columns:
            logger.warning(f"Cannot train Prophet for {dataset_name}: no value column")
            return {'status': 'SKIPPED', 'reason': 'no_value_column'}
        
        try:
            # Prepare data for Prophet
            prophet_df = df[[config['date_column'], config['value_column']]].copy()
            prophet_df.columns = ['ds', 'y']
            prophet_df = prophet_df.dropna()
            
            if len(prophet_df) < 30:
                logger.warning(f"Insufficient data for Prophet: {len(prophet_df)} rows")
                return {'status': 'SKIPPED', 'reason': 'insufficient_data'}
            
            # Train model
            model = ProphetModel()
            result = model.train(
                prophet_df,
                date_column='ds',
                value_column='y'
            )
            
            # Calculate metrics (simple validation)
            try:
                # Use last 20% for validation
                split_idx = int(len(prophet_df) * 0.8)
                train_data = prophet_df[:split_idx]
                test_data = prophet_df[split_idx:]
                
                # Retrain on train data for validation
                val_model = ProphetModel()
                val_model.train(train_data, date_column='ds', value_column='y')
                forecast = val_model.predict(periods=len(test_data))
                
                y_true = test_data['y'].values
                y_pred = forecast['yhat'].values[:len(y_true)]
                
                mape = np.mean(np.abs((y_true - y_pred) / (y_true + 1e-8))) * 100
                rmse = np.sqrt(np.mean((y_true - y_pred) ** 2))
                mae = np.mean(np.abs(y_true - y_pred))
                
                metrics = {'mape': float(mape), 'rmse': float(rmse), 'mae': float(mae)}
            except Exception as e:
                logger.warning(f"Could not calculate metrics: {e}")
                metrics = {'mape': None, 'rmse': None, 'mae': None}
            
            # Save model (using pickle)
            import pickle
            model_path = self.output_dir / 'models' / f'{dataset_name}_prophet.pkl'
            with open(model_path, 'wb') as f:
                pickle.dump(model, f)
            
            logger.info(f"Prophet model trained for {dataset_name}: MAPE={metrics.get('mape', 'N/A')}")
            
            return {
                'status': 'SUCCESS',
                'model_path': str(model_path),
                'metrics': metrics,
                'model': model
            }
            
        except Exception as e:
            logger.error(f"Error training Prophet for {dataset_name}: {e}")
            return {'status': 'FAILED', 'error': str(e)}
    
    def train_arima_model(self, df: pd.DataFrame, dataset_name: str) -> Dict[str, Any]:
        """
        Train ARIMA model on dataset
        
        Args:
            df: Preprocessed DataFrame
            dataset_name: Name of dataset
            
        Returns:
            Dictionary with training results
        """
        config = self.mvp_datasets[dataset_name]
        
        if not config['value_column'] or config['value_column'] not in df.columns:
            logger.warning(f"Cannot train ARIMA for {dataset_name}: no value column")
            return {'status': 'SKIPPED', 'reason': 'no_value_column'}
        
        try:
            # Prepare data
            value_series = df[config['value_column']].dropna()
            
            if len(value_series) < 30:
                logger.warning(f"Insufficient data for ARIMA: {len(value_series)} rows")
                return {'status': 'SKIPPED', 'reason': 'insufficient_data'}
            
            # Convert to DataFrame for ARIMA
            arima_df = pd.DataFrame({
                'y': value_series.values
            })
            
            # Train model
            model = ARIMAModel()
            result = model.train(
                value_series,
                exog=None,
                order=(2, 1, 2)
            )
            
            # Evaluate model
            try:
                # Use last 20% for evaluation
                split_idx = int(len(value_series) * 0.8)
                test_data = value_series[split_idx:]
                metrics = model.evaluate(test_data)
            except:
                metrics = {'mape': None, 'rmse': None, 'mae': None}
            
            # Save model (using pickle)
            import pickle
            model_path = self.output_dir / 'models' / f'{dataset_name}_arima.pkl'
            with open(model_path, 'wb') as f:
                pickle.dump(model, f)
            
            logger.info(f"ARIMA model trained for {dataset_name}: MAPE={metrics.get('mape', 'N/A')}")
            
            return {
                'status': 'SUCCESS',
                'model_path': str(model_path),
                'metrics': metrics,
                'model': model
            }
            
        except Exception as e:
            logger.error(f"Error training ARIMA for {dataset_name}: {e}")
            return {'status': 'FAILED', 'error': str(e)}
    
    def generate_forecasts(self, models: Dict[str, Dict[str, Any]], dataset_name: str, steps: int = 30) -> Dict[str, Any]:
        """
        Generate forecasts using trained models
        
        Args:
            models: Dictionary with trained models
            dataset_name: Name of dataset
            steps: Number of steps to forecast
            
        Returns:
            Dictionary with forecasts
        """
        forecasts = {}
        
        # Prophet forecast
        if 'prophet' in models and models['prophet']['status'] == 'SUCCESS':
            try:
                model = models['prophet']['model']
                forecast_df = model.predict(periods=steps)
                forecasts['prophet'] = {
                    'forecast': forecast_df['yhat'].tail(steps).tolist(),
                    'confidence_intervals': {
                        'lower': forecast_df['yhat_lower'].tail(steps).tolist(),
                        'upper': forecast_df['yhat_upper'].tail(steps).tolist()
                    }
                }
                logger.info(f"Prophet forecast generated for {dataset_name}")
            except Exception as e:
                logger.error(f"Error generating Prophet forecast: {e}")
                forecasts['prophet'] = {'error': str(e)}
        
        # ARIMA forecast
        if 'arima' in models and models['arima']['status'] == 'SUCCESS':
            try:
                model = models['arima']['model']
                forecast_df = model.predict(periods=steps)
                forecasts['arima'] = {
                    'forecast': forecast_df['yhat'].tolist(),
                    'confidence_intervals': {
                        'lower': forecast_df['yhat_lower'].tolist(),
                        'upper': forecast_df['yhat_upper'].tolist()
                    }
                }
                logger.info(f"ARIMA forecast generated for {dataset_name}")
            except Exception as e:
                logger.error(f"Error generating ARIMA forecast: {e}")
                forecasts['arima'] = {'error': str(e)}
        
        # Save forecasts
        forecast_path = self.output_dir / 'forecasts' / f'{dataset_name}_forecasts.json'
        with open(forecast_path, 'w') as f:
            json.dump(forecasts, f, indent=2, default=str)
        
        return forecasts
    
    def calculate_reorder_points(self, df: pd.DataFrame, dataset_name: str) -> Dict[str, Any]:
        """
        Calculate reorder points and safety stock
        
        Args:
            df: Preprocessed DataFrame
            dataset_name: Name of dataset
            
        Returns:
            Dictionary with reorder point calculations
        """
        config = self.mvp_datasets[dataset_name]
        
        if not config['value_column'] or config['value_column'] not in df.columns:
            return {'status': 'SKIPPED', 'reason': 'no_value_column'}
        
        try:
            value_series = df[config['value_column']].dropna()
            
            if len(value_series) < 30:
                return {'status': 'SKIPPED', 'reason': 'insufficient_data'}
            
            # Calculate statistics
            demand_mean = float(value_series.mean())
            demand_std = float(value_series.std())
            lead_time_mean = 14.0  # Default
            lead_time_std = 3.0  # Default
            service_level = 0.95
            
            # Calculate safety stock
            ss_calc = SafetyStockCalculator()
            safety_stock = ss_calc.calculate_simple(
                demand_std=demand_std,
                lead_time_days=lead_time_mean,
                service_level=service_level
            )
            
            # Calculate reorder point
            pp_calc = ReorderPointCalculator()
            reorder_point = pp_calc.calculate(
                demand=demand_mean,
                lead_time_days=lead_time_mean,
                safety_stock=safety_stock
            )
            
            result = {
                'status': 'SUCCESS',
                'demand_mean': demand_mean,
                'demand_std': demand_std,
                'safety_stock': float(safety_stock),
                'reorder_point': float(reorder_point),
                'service_level': service_level
            }
            
            logger.info(f"Reorder point calculated for {dataset_name}: PP={reorder_point:.2f}, SS={safety_stock:.2f}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error calculating reorder point for {dataset_name}: {e}")
            return {'status': 'FAILED', 'error': str(e)}
    
    def process_dataset(self, dataset_name: str) -> Dict[str, Any]:
        """
        Process single dataset through complete MVP pipeline
        
        Args:
            dataset_name: Name of dataset to process
            
        Returns:
            Dictionary with processing results
        """
        logger.info(f"Processing {dataset_name}...")
        
        results = {
            'dataset_name': dataset_name,
            'status': 'PENDING',
            'steps': {}
        }
        
        # Step 1: Load
        df = self.load_dataset(dataset_name)
        if df is None:
            results['status'] = 'FAILED'
            results['error'] = 'Failed to load dataset'
            return results
        results['steps']['load'] = {'status': 'SUCCESS', 'rows': len(df)}
        
        # Step 2: Preprocess
        df_processed = self.preprocess_dataset(df, dataset_name)
        results['steps']['preprocess'] = {'status': 'SUCCESS', 'rows': len(df_processed)}
        
        # Step 3: Feature engineering
        df_features = self.extract_basic_features(df_processed, dataset_name)
        results['steps']['features'] = {'status': 'SUCCESS', 'features': len(df_features.columns)}
        
        # Save processed data
        output_path = self.output_dir / 'processed_data' / f'{dataset_name}_processed.csv'
        df_features.to_csv(output_path, index=False)
        results['steps']['save'] = {'status': 'SUCCESS', 'path': str(output_path)}
        
        # Step 4: Train models
        models = {}
        models['prophet'] = self.train_prophet_model(df_features, dataset_name)
        models['arima'] = self.train_arima_model(df_features, dataset_name)
        results['steps']['models'] = models
        
        # Step 5: Generate forecasts
        forecasts = self.generate_forecasts(models, dataset_name, steps=30)
        results['steps']['forecasts'] = forecasts
        
        # Step 6: Calculate reorder points
        reorder_points = self.calculate_reorder_points(df_features, dataset_name)
        results['steps']['reorder_points'] = reorder_points
        
        results['status'] = 'SUCCESS'
        logger.info(f"Completed processing {dataset_name}")
        
        return results
    
    def run_mvp_pipeline(self) -> Dict[str, Any]:
        """
        Run complete MVP pipeline for all critical datasets
        
        Returns:
            Dictionary with complete results
        """
        logger.info("=" * 80)
        logger.info("PHASE 1: MVP - PROCESSING CRITICAL DATASETS")
        logger.info("=" * 80)
        
        results = {
            'phase': 'phase_1_mvp',
            'start_time': datetime.now().isoformat(),
            'datasets': {},
            'summary': {}
        }
        
        # Process each MVP dataset
        for dataset_name in self.mvp_datasets.keys():
            try:
                dataset_results = self.process_dataset(dataset_name)
                results['datasets'][dataset_name] = dataset_results
            except Exception as e:
                logger.error(f"Error processing {dataset_name}: {e}")
                results['datasets'][dataset_name] = {
                    'status': 'FAILED',
                    'error': str(e)
                }
        
        # Generate summary
        successful = sum(1 for r in results['datasets'].values() if r.get('status') == 'SUCCESS')
        total = len(results['datasets'])
        
        results['summary'] = {
            'total_datasets': total,
            'successful': successful,
            'failed': total - successful,
            'success_rate': successful / total if total > 0 else 0
        }
        
        results['end_time'] = datetime.now().isoformat()
        
        # Save results
        results_path = self.output_dir / 'reports' / 'phase_1_mvp_results.json'
        with open(results_path, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        logger.info("=" * 80)
        logger.info(f"PHASE 1 MVP COMPLETE: {successful}/{total} datasets processed successfully")
        logger.info("=" * 80)
        
        return results


def main():
    """Main execution function"""
    mvp = Phase1MVP()
    results = mvp.run_mvp_pipeline()
    return results


if __name__ == '__main__':
    main()

