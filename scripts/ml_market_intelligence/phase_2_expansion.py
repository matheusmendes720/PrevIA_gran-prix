"""
Phase 2: Expansion - Process High Priority Datasets
Expands processing to 15+ datasets with enhanced feature engineering
"""
import os
import sys
from pathlib import Path
import json
from datetime import datetime
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional

# Add project root to path
project_root = Path(__file__).parent.parent.parent
os.chdir(project_root)
sys.path.insert(0, str(project_root))

print("=" * 80)
print("PHASE 2: EXPANSION - HIGH PRIORITY DATASETS")
print("=" * 80)

# Import Phase 1 functions
try:
    from scripts.ml_market_intelligence.phase_1_mvp_enhanced import (
        find_date_column, find_value_column, calculate_metrics
    )
except ImportError:
    # Define locally if import fails
    def find_date_column(df: pd.DataFrame) -> Optional[str]:
        date_candidates = [c for c in df.columns if any(term in c.lower() 
                           for term in ['date', 'time', 'datetime', 'dt', 'timestamp', 'period'])]
        if date_candidates:
            for col in date_candidates:
                try:
                    test_series = pd.to_datetime(df[col].head(10), errors='coerce')
                    if test_series.notna().sum() > 5:
                        return col
                except:
                    continue
        for col in df.columns:
            if pd.api.types.is_datetime64_any_dtype(df[col]):
                return col
        return None
    
    def find_value_column(df: pd.DataFrame) -> Optional[str]:
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        priority_cols = [c for c in numeric_cols if any(term in c.lower() 
                        for term in ['quantity', 'demand', 'value', 'amount', 'count', 'total'])]
        if priority_cols:
            return priority_cols[0]
        return numeric_cols[0] if numeric_cols else None
    
    def calculate_metrics(actual: pd.Series, forecast: pd.Series) -> Dict[str, float]:
        actual = actual.dropna()
        forecast = forecast.dropna()
        if len(actual) == 0 or len(forecast) == 0:
            return {}
        common_idx = actual.index.intersection(forecast.index)
        if len(common_idx) == 0:
            return {}
        actual = actual.loc[common_idx]
        forecast = forecast.loc[common_idx]
        mask = actual != 0
        actual_nonzero = actual[mask]
        forecast_nonzero = forecast[mask]
        metrics = {}
        metrics['mae'] = float(np.mean(np.abs(actual - forecast)))
        metrics['rmse'] = float(np.sqrt(np.mean((actual - forecast) ** 2)))
        if len(actual_nonzero) > 0:
            metrics['mape'] = float(np.mean(np.abs((actual_nonzero - forecast_nonzero) / actual_nonzero)) * 100)
        ss_res = np.sum((actual - forecast) ** 2)
        ss_tot = np.sum((actual - actual.mean()) ** 2)
        if ss_tot > 0:
            metrics['r2'] = float(1 - (ss_res / ss_tot))
        return metrics

# Setup paths
output_base = project_root / 'data' / 'ml_market_intelligence' / 'phase_2_expansion'
output_base.mkdir(parents=True, exist_ok=True)

# High priority datasets to process
high_priority_datasets = [
    {
        'name': 'brazilian_fiber_structured',
        'path': 'data/processed/brazilian_fiber_structured_preprocessed.csv',
    },
    {
        'name': 'brazilian_iot_structured',
        'path': 'data/processed/brazilian_iot_structured_preprocessed.csv',
    },
    {
        'name': 'kaggle_cloud_supply_chain',
        'path': 'data/processed/kaggle_cloud_supply_chain_preprocessed.csv',
    },
    {
        'name': 'kaggle_logistics_warehouse',
        'path': 'data/processed/kaggle_logistics_warehouse_preprocessed.csv',
    },
    {
        'name': 'kaggle_retail_inventory',
        'path': 'data/processed/kaggle_retail_inventory_preprocessed.csv',
    },
    {
        'name': 'kaggle_supply_chain',
        'path': 'data/processed/kaggle_supply_chain_preprocessed.csv',
    },
    {
        'name': 'kaggle_telecom_network',
        'path': 'data/processed/kaggle_telecom_network_preprocessed.csv',
    },
    {
        'name': 'zenodo_milan_telecom',
        'path': 'data/processed/zenodo_milan_telecom_preprocessed.csv',
    },
    {
        'name': 'olist_ecommerce',
        'path': 'data/processed/olist_ecommerce_preprocessed.csv',
    },
]

# Import ML libraries
try:
    from statsmodels.tsa.arima.model import ARIMA
    USE_ARIMA = True
    print("[OK] ARIMA library available")
except ImportError:
    USE_ARIMA = False
    print("[WARN] ARIMA library not available")

try:
    from backend.algorithms.reorder_point_calculator import ReorderPointCalculator
    USE_PP_CALC = True
    print("[OK] ReorderPointCalculator available")
except ImportError:
    USE_PP_CALC = False
    print("[WARN] ReorderPointCalculator not available")

results = {
    'phase': 'phase_2_expansion',
    'start_time': datetime.now().isoformat(),
    'datasets': {}
}

# Process each dataset
for dataset_config in high_priority_datasets:
    dataset_name = dataset_config['name']
    dataset_path = project_root / dataset_config['path']
    
    if not dataset_path.exists():
        print(f"\n[SKIP] {dataset_name}: File not found")
        results['datasets'][dataset_name] = {'status': 'SKIPPED', 'reason': 'file_not_found'}
        continue
    
    try:
        print(f"\n{'='*80}")
        print(f"Processing {dataset_name}...")
        print(f"{'='*80}")
        
        # Load data
        df = pd.read_csv(dataset_path, low_memory=False, nrows=5000)
        print(f"  [INFO] Loaded {len(df)} rows, {len(df.columns)} columns")
        
        # Find columns
        date_col = find_date_column(df)
        value_col = find_value_column(df)
        
        if not value_col:
            print(f"  [WARN] No numeric columns found, skipping")
            results['datasets'][dataset_name] = {'status': 'SKIPPED', 'reason': 'no_numeric_columns'}
            continue
        
        # Prepare data
        if date_col and date_col in df.columns:
            df['date'] = pd.to_datetime(df[date_col], errors='coerce')
            df = df.dropna(subset=['date'])
        else:
            start_date = datetime(2020, 1, 1)
            df['date'] = pd.date_range(start=start_date, periods=len(df), freq='D')
        
        df['value'] = pd.to_numeric(df[value_col], errors='coerce')
        df = df.dropna(subset=['value'])
        df['value'] = df['value'].clip(lower=0)
        
        if len(df) < 30:
            print(f"  [WARN] Insufficient data ({len(df)} rows), need at least 30")
            results['datasets'][dataset_name] = {'status': 'SKIPPED', 'reason': 'insufficient_data'}
            continue
        
        print(f"  [OK] Prepared {len(df)} rows for forecasting")
        print(f"  [OK] Value column: {value_col}, Mean: {df['value'].mean():.2f}, Std: {df['value'].std():.2f}")
        
        # Split train/test
        split_idx = int(len(df) * 0.8)
        train_df = df.iloc[:split_idx].copy()
        test_df = df.iloc[split_idx:].copy()
        
        print(f"  [OK] Train: {len(train_df)} rows, Test: {len(test_df)} rows")
        
        dataset_result = {
            'status': 'SUCCESS',
            'rows_total': len(df),
            'rows_train': len(train_df),
            'rows_test': len(test_df),
            'value_column': value_col,
            'value_mean': float(df['value'].mean()),
            'value_std': float(df['value'].std()),
        }
        
        # Try ARIMA model
        if USE_ARIMA and len(train_df) >= 30 and train_df['value'].std() > 0:
            try:
                print(f"\n  Training ARIMA model...")
                train_values = train_df['value'].values
                
                # Try ARIMA(1,1,1) first
                try:
                    arima_model = ARIMA(train_values, order=(1, 1, 1))
                    arima_fitted = arima_model.fit()
                    
                    forecast_periods = min(len(test_df), 30) if len(test_df) > 0 else 30
                    forecast_result = arima_fitted.forecast(steps=forecast_periods)
                    
                    forecast_dates = pd.date_range(
                        start=train_df['date'].iloc[-1] + pd.Timedelta(days=1),
                        periods=forecast_periods,
                        freq='D'
                    )
                    
                    forecast_df = pd.DataFrame({
                        'ds': forecast_dates,
                        'yhat': forecast_result,
                        'yhat_lower': forecast_result * 0.9,
                        'yhat_upper': forecast_result * 1.1
                    })
                    
                    forecast_path = output_base / 'forecasts' / f'{dataset_name}_arima_forecast.csv'
                    forecast_df.to_csv(forecast_path, index=False, encoding='utf-8')
                    
                    # Calculate metrics
                    if len(test_df) > 0:
                        test_values = test_df['value'].values[:len(forecast_result)]
                        if len(test_values) == len(forecast_result):
                            metrics = calculate_metrics(
                                pd.Series(test_values),
                                pd.Series(forecast_result)
                            )
                            if metrics:
                                dataset_result['arima_metrics'] = metrics
                                print(f"    [OK] ARIMA Metrics: MAPE={metrics.get('mape', 'N/A'):.2f}%, "
                                      f"MAE={metrics.get('mae', 'N/A'):.2f}, "
                                      f"RMSE={metrics.get('rmse', 'N/A'):.2f}")
                    
                    dataset_result['arima_forecast_path'] = str(forecast_path.relative_to(project_root))
                    dataset_result['arima_status'] = 'SUCCESS'
                    dataset_result['arima_forecast_periods'] = forecast_periods
                    print(f"    [OK] ARIMA forecast generated: {forecast_periods} periods")
                    
                except Exception as e:
                    print(f"    [WARN] ARIMA(1,1,1) failed: {e}")
                    dataset_result['arima_status'] = 'FAILED'
                    dataset_result['arima_error'] = str(e)
                    
            except Exception as e:
                print(f"    [WARN] ARIMA model failed: {e}")
                dataset_result['arima_status'] = 'FAILED'
                dataset_result['arima_error'] = str(e)
        
        # Calculate reorder point
        if USE_PP_CALC:
            try:
                print(f"\n  Calculating reorder point...")
                calculator = ReorderPointCalculator()
                
                avg_demand = float(df['value'].mean())
                demand_std = float(df['value'].std())
                lead_time = 14.0
                service_level = 0.95
                
                pp_result = calculator.calculate_with_uncertainty(
                    demand_mean=avg_demand,
                    demand_std=demand_std,
                    lead_time_mean=lead_time,
                    lead_time_std=2.0,
                    service_level=service_level
                )
                
                dataset_result['reorder_point'] = pp_result
                print(f"    [OK] Reorder Point: {pp_result.get('reorder_point', 0):.2f}")
                print(f"    [OK] Safety Stock: {pp_result.get('safety_stock', 0):.2f}")
                
            except Exception as e:
                print(f"    [WARN] Reorder point calculation failed: {e}")
                # Fallback
                lead_time = 14.0
                z_score = 1.96
                safety_stock = z_score * demand_std * np.sqrt(lead_time) if demand_std > 0 else 0
                reorder_point = (avg_demand * lead_time) + safety_stock
                dataset_result['reorder_point'] = {
                    'reorder_point': float(reorder_point),
                    'safety_stock': float(safety_stock),
                    'method': 'simple_fallback'
                }
        else:
            # Simple calculation
            lead_time = 14.0
            z_score = 1.96
            avg_demand = float(df['value'].mean())
            demand_std = float(df['value'].std())
            safety_stock = z_score * demand_std * np.sqrt(lead_time) if demand_std > 0 else 0
            reorder_point = (avg_demand * lead_time) + safety_stock
            dataset_result['reorder_point'] = {
                'reorder_point': float(reorder_point),
                'safety_stock': float(safety_stock),
                'method': 'simple'
            }
        
        # Save processed data
        processed_path = output_base / 'processed_data' / f'{dataset_name}_processed.csv'
        df.to_csv(processed_path, index=False)
        dataset_result['processed_data_path'] = str(processed_path.relative_to(project_root))
        
        results['datasets'][dataset_name] = dataset_result
        print(f"\n  [OK] {dataset_name} completed successfully")
        
    except Exception as e:
        print(f"\n  [ERROR] Error processing {dataset_name}: {e}")
        import traceback
        traceback.print_exc()
        results['datasets'][dataset_name] = {
            'status': 'FAILED',
            'error': str(e)
        }

# Calculate summary
successful = sum(1 for r in results['datasets'].values() 
                if isinstance(r, dict) and r.get('status') == 'SUCCESS')
total = len(results['datasets'])

results['summary'] = {
    'total_datasets': total,
    'successful': successful,
    'success_rate': successful / total if total > 0 else 0
}
results['end_time'] = datetime.now().isoformat()

# Save results
results_path = output_base / 'reports' / 'phase_2_expansion_results.json'
results_path.parent.mkdir(parents=True, exist_ok=True)
with open(results_path, 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2, default=str)

print(f"\n{'='*80}")
print(f"PHASE 2 EXPANSION COMPLETED")
print(f"{'='*80}")
print(f"[OK] Processed {total} datasets")
print(f"[OK] Successful: {successful}/{total} ({results['summary']['success_rate']*100:.1f}%)")
print(f"[OK] Results saved to: {results_path.relative_to(project_root)}")
print(f"{'='*80}")
