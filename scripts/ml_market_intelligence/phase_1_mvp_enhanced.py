"""
Phase 1 MVP Enhanced - Integrates existing ML models
Uses ProphetModel, ReorderPointCalculator, and generates real forecasts
"""
import os
import sys
from pathlib import Path
import json
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional

# Add project root to path
project_root = Path(__file__).parent.parent.parent
os.chdir(project_root)
sys.path.insert(0, str(project_root))

print("=" * 80)
print("PHASE 1 MVP ENHANCED - ML MODELS INTEGRATION")
print("=" * 80)

# Import existing classes
ProphetModel = None
ReorderPointCalculator = None
USE_PROPHEt = False  # Disable Prophet for now due to circular imports

# Try using Prophet directly (simplified version)
try:
    from prophet import Prophet
    USE_PROPHEt = True
    print("[OK] Prophet library available")
except ImportError:
    print("[WARN] Prophet library not installed. Install with: pip install prophet")
    USE_PROPHEt = False

# Try using ARIMA as alternative
try:
    from statsmodels.tsa.arima.model import ARIMA
    from statsmodels.tsa.stattools import adfuller
    USE_ARIMA = True
    print("[OK] ARIMA library available")
except ImportError:
    print("[WARN] ARIMA library not available (statsmodels)")
    USE_ARIMA = False

# Try importing ReorderPointCalculator
try:
    from backend.algorithms.reorder_point_calculator import ReorderPointCalculator
    print("[OK] Successfully imported ReorderPointCalculator")
except ImportError as e:
    print(f"[WARN] Could not import ReorderPointCalculator: {e}")
    ReorderPointCalculator = None

if not USE_PROPHEt and not ReorderPointCalculator:
    print("  Continuing with basic calculations...")

# Setup paths
output_base = project_root / 'data' / 'ml_market_intelligence' / 'phase_1_mvp'
output_base.mkdir(parents=True, exist_ok=True)

# Datasets to process
datasets_config = [
    {
        'name': 'zenodo_broadband_brazil',
        'path': 'data/processed/zenodo_broadband_brazil_preprocessed.csv',
        'date_col': 'date',
        'value_col': None  # Will auto-detect
    },
    {
        'name': 'brazilian_operators_structured',
        'path': 'data/processed/brazilian_operators_structured_preprocessed.csv',
        'date_col': 'date',
        'value_col': None
    },
    {
        'name': 'kaggle_equipment_failure',
        'path': 'data/processed/kaggle_equipment_failure_preprocessed.csv',
        'date_col': 'date',
        'value_col': None
    },
    {
        'name': 'unified_dataset_with_factors',
        'path': 'data/processed/unified_dataset_with_factors.csv',
        'date_col': 'date',
        'value_col': None
    },
    {
        'name': 'kaggle_daily_demand',
        'path': 'data/processed/kaggle_daily_demand_preprocessed.csv',
        'date_col': None,  # Will auto-detect or create synthetic
        'value_col': None
    },
    {
        'name': 'brazilian_demand_factors',
        'path': 'data/processed/brazilian_demand_factors_preprocessed.csv',
        'date_col': None,
        'value_col': None
    },
    {
        'name': 'github_network_fault',
        'path': 'data/processed/github_network_fault_preprocessed.csv',
        'date_col': None,
        'value_col': None
    },
    {
        'name': 'kaggle_smart_logistics',
        'path': 'data/processed/kaggle_smart_logistics_preprocessed.csv',
        'date_col': None,
        'value_col': None
    },
]

results = {
    'phase': 'phase_1_mvp_enhanced',
    'start_time': datetime.now().isoformat(),
    'datasets': {}
}

def find_date_column(df: pd.DataFrame) -> Optional[str]:
    """Find date column in dataframe using multiple strategies"""
    # Strategy 1: Check for common date column names
    date_candidates = [c for c in df.columns if any(term in c.lower() 
                       for term in ['date', 'time', 'datetime', 'dt', 'timestamp', 'period'])]
    if date_candidates:
        # Try to parse the first candidate
        for col in date_candidates:
            try:
                test_series = pd.to_datetime(df[col].head(10), errors='coerce')
                if test_series.notna().sum() > 5:  # At least 50% valid dates
                    return col
            except:
                continue
    
    # Strategy 2: Check if any column is already datetime type
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            return col
    
    # Strategy 3: Try to parse object columns as dates
    for col in df.columns:
        if df[col].dtype == 'object':
            try:
                test_series = pd.to_datetime(df[col].head(10), errors='coerce')
                if test_series.notna().sum() > 5:
                    return col
            except:
                continue
    
    return None

def find_value_column(df: pd.DataFrame) -> Optional[str]:
    """Find numeric value column for forecasting"""
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    # Prefer columns with 'quantity', 'demand', 'value', 'amount'
    priority_cols = [c for c in numeric_cols if any(term in c.lower() 
                    for term in ['quantity', 'demand', 'value', 'amount', 'count', 'total'])]
    if priority_cols:
        return priority_cols[0]
    return numeric_cols[0] if numeric_cols else None

def calculate_metrics(actual: pd.Series, forecast: pd.Series) -> Dict[str, float]:
    """Calculate forecast accuracy metrics"""
    actual = actual.dropna()
    forecast = forecast.dropna()
    
    if len(actual) == 0 or len(forecast) == 0:
        return {}
    
    # Align series
    common_idx = actual.index.intersection(forecast.index)
    if len(common_idx) == 0:
        return {}
    
    actual = actual.loc[common_idx]
    forecast = forecast.loc[common_idx]
    
    # Remove zeros for MAPE calculation
    mask = actual != 0
    actual_nonzero = actual[mask]
    forecast_nonzero = forecast[mask]
    
    metrics = {}
    
    # MAE
    metrics['mae'] = float(np.mean(np.abs(actual - forecast)))
    
    # RMSE
    metrics['rmse'] = float(np.sqrt(np.mean((actual - forecast) ** 2)))
    
    # MAPE (only for non-zero values)
    if len(actual_nonzero) > 0:
        metrics['mape'] = float(np.mean(np.abs((actual_nonzero - forecast_nonzero) / actual_nonzero)) * 100)
    
    # R²
    ss_res = np.sum((actual - forecast) ** 2)
    ss_tot = np.sum((actual - actual.mean()) ** 2)
    if ss_tot > 0:
        metrics['r2'] = float(1 - (ss_res / ss_tot))
    
    return metrics

# Process each dataset
for dataset_config in datasets_config:
    dataset_name = dataset_config['name']
    dataset_path = project_root / dataset_config['path']
    
    if not dataset_path.exists():
        print(f"\n✗ {dataset_name}: File not found")
        results['datasets'][dataset_name] = {'status': 'SKIPPED', 'reason': 'file_not_found'}
        continue
    
    try:
        print(f"\n{'='*80}")
        print(f"Processing {dataset_name}...")
        print(f"{'='*80}")
        
        # Load data
        df = pd.read_csv(dataset_path, low_memory=False, nrows=5000)
        print(f"  [INFO] Loaded {len(df)} rows, {len(df.columns)} columns")
        
        # Find date and value columns
        date_col = dataset_config.get('date_col') or find_date_column(df)
        value_col = dataset_config.get('value_col') or find_value_column(df)
        
        if not value_col:
            print(f"  [WARN] No numeric columns found, skipping")
            results['datasets'][dataset_name] = {
                'status': 'SKIPPED',
                'reason': 'no_numeric_columns'
            }
            continue
        
        # Prepare data
        if date_col and date_col in df.columns:
            df['date'] = pd.to_datetime(df[date_col], errors='coerce')
            # Remove rows with invalid dates
            df = df.dropna(subset=['date'])
        else:
            # Create synthetic date column from index (daily frequency)
            print(f"  [WARN] No date column found, creating synthetic dates from index")
            start_date = datetime(2020, 1, 1)
            df['date'] = pd.date_range(start=start_date, periods=len(df), freq='D')
            df['date'] = pd.to_datetime(df['date'])
        
        df['value'] = pd.to_numeric(df[value_col], errors='coerce')
        df = df.dropna(subset=['value'])
        df['value'] = df['value'].clip(lower=0)
        
        if len(df) < 30:
            print(f"  [WARN] Insufficient data ({len(df)} rows), need at least 30")
            results['datasets'][dataset_name] = {
                'status': 'SKIPPED',
                'reason': 'insufficient_data'
            }
            continue
        
        # Sort by date if available
        if 'date' in df.columns and df['date'].notna().any():
            df = df.sort_values('date')
            df = df.dropna(subset=['date'])
        
        print(f"  [OK] Prepared {len(df)} rows for forecasting")
        print(f"  [OK] Value column: {value_col}, Mean: {df['value'].mean():.2f}, Std: {df['value'].std():.2f}")
        
        # Split train/test (80/20)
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
        
        # Try ARIMA model first (more robust)
        if USE_ARIMA and len(train_df) >= 30 and train_df['value'].std() > 0:
            try:
                print(f"\n  Training ARIMA model...")
                
                # Prepare data for ARIMA (needs to be stationary)
                train_values = train_df['value'].values
                
                # Simple differencing if needed (check stationarity roughly)
                if train_values.std() > train_values.mean() * 0.5:  # High variance, try differencing
                    diff_values = np.diff(train_values)
                    if len(diff_values) > 0 and diff_values.std() < train_values.std():
                        train_values = diff_values
                        use_diff = True
                    else:
                        use_diff = False
                else:
                    use_diff = False
                
                # Try simple ARIMA(1,1,1) first
                try:
                    arima_model = ARIMA(train_values, order=(1, 1, 1))
                    arima_fitted = arima_model.fit()
                    
                    # Generate forecast
                    forecast_periods = min(len(test_df), 30) if len(test_df) > 0 else 30
                    forecast_result = arima_fitted.forecast(steps=forecast_periods)
                    
                    # If we used differencing, need to integrate back
                    if use_diff:
                        last_value = train_df['value'].iloc[-1]
                        forecast_result = np.cumsum(forecast_result) + last_value
                    
                    # Create forecast dataframe
                    forecast_dates = pd.date_range(
                        start=train_df['date'].iloc[-1] + pd.Timedelta(days=1),
                        periods=forecast_periods,
                        freq='D'
                    ) if 'date' in train_df.columns else pd.date_range(
                        start=datetime.now(),
                        periods=forecast_periods,
                        freq='D'
                    )
                    
                    forecast_df = pd.DataFrame({
                        'ds': forecast_dates,
                        'yhat': forecast_result,
                        'yhat_lower': forecast_result * 0.9,  # Simple confidence interval
                        'yhat_upper': forecast_result * 1.1
                    })
                    
                    # Save forecast
                    forecast_path = output_base / 'forecasts' / f'{dataset_name}_arima_forecast.csv'
                    forecast_df.to_csv(forecast_path, index=False, encoding='utf-8')
                    
                    # Calculate metrics if we have test data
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
                                      f"RMSE={metrics.get('rmse', 'N/A'):.2f}, "
                                      f"R2={metrics.get('r2', 'N/A'):.3f}")
                    
                    dataset_result['arima_forecast_path'] = str(forecast_path.relative_to(project_root))
                    dataset_result['arima_status'] = 'SUCCESS'
                    dataset_result['arima_forecast_periods'] = forecast_periods
                    print(f"    [OK] ARIMA forecast generated: {forecast_periods} periods")
                    
                except Exception as arima_error:
                    print(f"    [WARN] ARIMA(1,1,1) failed, trying simpler model: {arima_error}")
                    # Try even simpler model
                    try:
                        arima_model = ARIMA(train_values, order=(1, 0, 0))  # Simple AR(1)
                        arima_fitted = arima_model.fit()
                        forecast_periods = min(len(test_df), 30) if len(test_df) > 0 else 30
                        forecast_result = arima_fitted.forecast(steps=forecast_periods)
                        
                        forecast_dates = pd.date_range(
                            start=train_df['date'].iloc[-1] + pd.Timedelta(days=1),
                            periods=forecast_periods,
                            freq='D'
                        ) if 'date' in train_df.columns else pd.date_range(
                            start=datetime.now(),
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
                        
                        dataset_result['arima_forecast_path'] = str(forecast_path.relative_to(project_root))
                        dataset_result['arima_status'] = 'SUCCESS'
                        dataset_result['arima_forecast_periods'] = forecast_periods
                        print(f"    [OK] ARIMA(1,0,0) forecast generated: {forecast_periods} periods")
                    except Exception as e2:
                        print(f"    [WARN] ARIMA failed completely: {e2}")
                        dataset_result['arima_status'] = 'FAILED'
                        dataset_result['arima_error'] = str(e2)
                        
            except Exception as e:
                print(f"    [WARN] ARIMA model failed: {e}")
                dataset_result['arima_status'] = 'FAILED'
                dataset_result['arima_error'] = str(e)
        
        # Try Prophet model if available (using direct Prophet library)
        if USE_PROPHEt and 'date' in train_df.columns and train_df['date'].notna().any() and len(train_df) >= 30:
            try:
                print(f"\n  Training Prophet model...")
                
                # Prepare Prophet format
                prophet_train = train_df[['date', 'value']].copy()
                prophet_train.columns = ['ds', 'y']
                prophet_train = prophet_train.dropna()
                prophet_train = prophet_train.sort_values('ds')
                
                # Remove duplicates on date
                prophet_train = prophet_train.drop_duplicates(subset=['ds'])
                
                # Ensure we have enough data
                if len(prophet_train) >= 30:
                    # Initialize and train Prophet directly with more robust settings
                    try:
                        # Disable problematic seasonalities for small datasets
                        yearly_seasonality = len(prophet_train) > 365
                        weekly_seasonality = len(prophet_train) > 14
                        
                        prophet_model = Prophet(
                            yearly_seasonality=yearly_seasonality,
                            weekly_seasonality=weekly_seasonality,
                            daily_seasonality=False,
                            seasonality_mode='additive',  # Try additive first
                            changepoint_prior_scale=0.05,  # More conservative
                            interval_width=0.80
                        )
                        prophet_model.fit(prophet_train)
                        
                        # Generate forecast
                        forecast_periods = min(len(test_df), 30) if len(test_df) > 0 else 30
                        future = prophet_model.make_future_dataframe(periods=forecast_periods)
                        forecast_df = prophet_model.predict(future)
                        # Get only future periods
                        forecast_df = forecast_df.tail(forecast_periods)[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]
                        
                        # Save forecast
                        forecast_path = output_base / 'forecasts' / f'{dataset_name}_prophet_forecast.csv'
                        forecast_df.to_csv(forecast_path, index=False, encoding='utf-8')
                        
                        # Calculate metrics if we have test data
                        if len(test_df) > 0 and 'date' in test_df.columns:
                            # Prepare test data
                            test_prep = test_df[['date', 'value']].copy()
                            test_prep['date'] = pd.to_datetime(test_prep['date'])
                            test_prep = test_prep.sort_values('date')
                            
                            # Align forecast with test data
                            forecast_dates = pd.to_datetime(forecast_df['ds'])
                            forecast_series = pd.Series(
                                forecast_df['yhat'].values,
                                index=forecast_dates
                            )
                            
                            # Get matching forecasts for test dates
                            aligned_forecasts = []
                            aligned_actuals = []
                            
                            for _, row in test_prep.iterrows():
                                test_date = row['date']
                                # Find closest forecast date
                                time_diffs = (forecast_dates - test_date).abs()
                                closest_idx = time_diffs.idxmin()
                                
                                if time_diffs.loc[closest_idx] <= pd.Timedelta(days=1):
                                    aligned_forecasts.append(forecast_df.loc[closest_idx, 'yhat'])
                                    aligned_actuals.append(row['value'])
                            
                            if len(aligned_forecasts) > 0 and len(aligned_actuals) > 0:
                                metrics = calculate_metrics(
                                    pd.Series(aligned_actuals),
                                    pd.Series(aligned_forecasts)
                                )
                                if metrics:
                                    dataset_result['prophet_metrics'] = metrics
                                    print(f"    [OK] Prophet Metrics: MAPE={metrics.get('mape', 'N/A'):.2f}%, "
                                          f"MAE={metrics.get('mae', 'N/A'):.2f}, "
                                          f"RMSE={metrics.get('rmse', 'N/A'):.2f}, "
                                          f"R2={metrics.get('r2', 'N/A'):.3f}")
                        
                        dataset_result['prophet_forecast_path'] = str(forecast_path.relative_to(project_root))
                        dataset_result['prophet_status'] = 'SUCCESS'
                        dataset_result['prophet_forecast_periods'] = forecast_periods
                        print(f"    [OK] Prophet forecast generated: {forecast_periods} periods")
                    except Exception as train_error:
                        print(f"    [WARN] Prophet training failed: {train_error}")
                        dataset_result['prophet_status'] = 'FAILED'
                        dataset_result['prophet_error'] = str(train_error)
                else:
                    print(f"    [WARN] Insufficient data for Prophet: {len(prophet_train)} rows (need 30+)")
                    dataset_result['prophet_status'] = 'SKIPPED'
                    dataset_result['prophet_error'] = f'Insufficient data: {len(prophet_train)} rows'
                        
            except Exception as e:
                print(f"    [WARN] Prophet model failed: {e}")
                import traceback
                traceback.print_exc()
                dataset_result['prophet_status'] = 'FAILED'
                dataset_result['prophet_error'] = str(e)
        else:
            if not USE_PROPHEt:
                print(f"  [WARN] Prophet library not available")
            elif 'date' not in train_df.columns or not train_df['date'].notna().any():
                print(f"  [WARN] No valid date column for Prophet")
            elif len(train_df) < 30:
                print(f"  [WARN] Insufficient data for Prophet: {len(train_df)} rows (need 30+)")
            dataset_result['prophet_status'] = 'SKIPPED'
        
        # Calculate reorder point using existing calculator
        if ReorderPointCalculator:
            try:
                print(f"\n  Calculating reorder point...")
                calculator = ReorderPointCalculator()
                
                # Use forecast mean or historical mean
                avg_demand = float(df['value'].mean())
                demand_std = float(df['value'].std())
                lead_time = 14.0
                service_level = 0.95
                
                # Calculate with uncertainty
                pp_result = calculator.calculate_with_uncertainty(
                    demand_mean=avg_demand,
                    demand_std=demand_std,
                    lead_time_mean=lead_time,
                    lead_time_std=2.0,
                    service_level=service_level
                )
                
                dataset_result['reorder_point'] = pp_result
                print(f"    ✓ Reorder Point: {pp_result.get('reorder_point', 0):.2f}")
                print(f"    ✓ Safety Stock: {pp_result.get('safety_stock', 0):.2f}")
                
            except Exception as e:
                print(f"    [WARN] Reorder point calculation failed: {e}")
                # Fallback to simple calculation
                lead_time = 14.0
                z_score = 1.96
                avg_demand = float(df['value'].mean())
                demand_std = float(df['value'].std())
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
results_path = output_base / 'reports' / 'phase_1_mvp_enhanced_results.json'
with open(results_path, 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2, default=str)

print(f"\n{'='*80}")
print(f"PHASE 1 MVP ENHANCED COMPLETED")
print(f"{'='*80}")
print(f"[OK] Processed {total} datasets")
print(f"[OK] Successful: {successful}/{total} ({results['summary']['success_rate']*100:.1f}%)")
print(f"[OK] Results saved to: {results_path.relative_to(project_root)}")
print(f"{'='*80}")

