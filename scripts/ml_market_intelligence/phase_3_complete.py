"""
Phase 3: Complete Processing - All Available Datasets
Processes all available datasets with full ML pipeline integration
"""
import os
import sys
from pathlib import Path
import json
from datetime import datetime
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional
import importlib.util
import warnings

# Suppress warnings
warnings.filterwarnings("ignore", category=UserWarning, module="statsmodels")
warnings.filterwarnings("ignore", category=FutureWarning, module="statsmodels")

# Add project root to path
project_root = Path(__file__).parent.parent.parent
os.chdir(project_root)
sys.path.insert(0, str(project_root))

print("=" * 80)
print("PHASE 3: COMPLETE PROCESSING - ALL DATASETS")
print("=" * 80)

# Import classes dynamically
ARIMAModel = None
ReorderPointCalculator = None

try:
    arima_spec = importlib.util.spec_from_file_location(
        "ARIMAModel", str(project_root / "backend" / "services" / "ml_models" / "arima_model.py")
    )
    if arima_spec and arima_spec.loader:
        arima_module = importlib.util.module_from_spec(arima_spec)
        sys.modules["backend.services.ml_models.arima_model"] = arima_module
        arima_spec.loader.exec_module(arima_module)
        ARIMAModel = arima_module.ARIMAModel
        print("[OK] ARIMA available")
except Exception as e:
    print(f"[WARN] ARIMA: {e}")

try:
    rp_spec = importlib.util.spec_from_file_location(
        "ReorderPointCalculator", str(project_root / "backend" / "algorithms" / "reorder_point_calculator.py")
    )
    if rp_spec and rp_spec.loader:
        rp_module = importlib.util.module_from_spec(rp_spec)
        sys.modules["backend.algorithms.reorder_point_calculator"] = rp_module
        rp_spec.loader.exec_module(rp_module)
        ReorderPointCalculator = rp_module.ReorderPointCalculator
        print("[OK] ReorderPointCalculator available")
except Exception as e:
    print(f"[WARN] ReorderPointCalculator: {e}")

# Setup paths
output_base = project_root / 'data' / 'ml_market_intelligence' / 'phase_3_complete'
output_base.mkdir(parents=True, exist_ok=True)

# Find all preprocessed datasets
processed_data_dir = project_root / 'data' / 'processed'
datasets_config = []

if processed_data_dir.exists():
    for csv_file in processed_data_dir.glob('*_preprocessed.csv'):
        dataset_name = csv_file.stem.replace('_preprocessed', '')
        datasets_config.append({
            'name': dataset_name,
            'path': str(csv_file.relative_to(project_root)),
            'date_col': None,
            'value_col': None
        })
    print(f"[OK] Found {len(datasets_config)} preprocessed datasets")
else:
    print(f"[WARN] Processed data directory not found")
    datasets_config = []

results = {
    'phase': 'phase_3_complete',
    'start_time': datetime.now().isoformat(),
    'datasets': {},
    'summary': {'total_datasets': len(datasets_config), 'processed': 0, 'successful': 0, 'failed': 0, 'skipped': 0}
}

def find_date_column(df: pd.DataFrame) -> Optional[str]:
    """Find date column using multiple strategies"""
    # Strategy 1: Check for common date column names with validation
    date_candidates = [c for c in df.columns if any(term in c.lower() 
                       for term in ['date', 'time', 'datetime', 'dt', 'timestamp', 'period', 'ds'])]
    if date_candidates:
        # Try to parse and validate each candidate
        for col in date_candidates:
            try:
                test_series = pd.to_datetime(df[col].head(20), errors='coerce')
                if test_series.notna().sum() > 10:  # At least 50% valid dates
                    return col
            except:
                continue
        # If validation failed, try priority order
        for priority in ['date', 'ds', 'datetime', 'timestamp']:
            for col in date_candidates:
                if priority in col.lower():
                    return col
        # Return first candidate if no validation worked
        return date_candidates[0]
    
    # Strategy 2: Check if any column is already datetime type
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            return col
    
    # Strategy 3: Try to parse object columns as dates
    for col in df.columns:
        if df[col].dtype == 'object':
            try:
                test_series = pd.to_datetime(df[col].head(20), errors='coerce')
                if test_series.notna().sum() > 10:
                    return col
            except:
                continue
    
    return None

def find_value_column(df: pd.DataFrame) -> Optional[str]:
    """Find numeric value column for forecasting"""
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if not numeric_cols:
        return None
    
    # Priority terms for value columns
    priority_terms = ['quantity', 'demand', 'value', 'amount', 'count', 'total', 'price', 'sales', 'volume', 'units']
    priority_cols = [c for c in numeric_cols if any(term in c.lower() for term in priority_terms)]
    if priority_cols:
        return priority_cols[0]
    
    # Exclude terms that are likely not value columns
    exclude_terms = ['id', 'index', 'lead_time', 'lt', 'days', 'year', 'month', 'day', 'hour', 'minute', 'second']
    filtered = [c for c in numeric_cols if not any(term in c.lower() for term in exclude_terms)]
    
    if filtered:
        # Prefer columns with variation (not constant)
        for col in filtered:
            if df[col].std() > 0:
                return col
        return filtered[0]
    
    # Last resort: return first numeric column if it has variation
    for col in numeric_cols:
        if df[col].std() > 0:
            return col
    
    return numeric_cols[0] if numeric_cols else None

def calculate_metrics(actual: pd.Series, forecast: pd.Series) -> Dict[str, float]:
    """Calculate forecast metrics"""
    actual = actual.dropna()
    forecast = forecast.dropna()
    if len(actual) == 0 or len(forecast) == 0:
        return {}
    min_len = min(len(actual), len(forecast))
    actual = actual.iloc[:min_len]
    forecast = forecast.iloc[:min_len]
    mask = actual != 0
    actual_nonzero = actual[mask]
    forecast_nonzero = forecast[mask]
    metrics = {}
    metrics['mae'] = float(np.mean(np.abs(actual - forecast)))
    metrics['rmse'] = float(np.sqrt(np.mean((actual - forecast) ** 2)))
    if len(actual_nonzero) > 0:
        metrics['mape'] = float(np.mean(np.abs((actual_nonzero - forecast_nonzero) / actual_nonzero)) * 100)
    else:
        metrics['mape'] = np.nan
    ss_res = np.sum((actual - forecast) ** 2)
    ss_tot = np.sum((actual - actual.mean()) ** 2)
    metrics['r2'] = float(1 - (ss_res / ss_tot)) if ss_tot > 0 else (1.0 if ss_res == 0 else np.nan)
    return metrics

# Process each dataset
for idx, config in enumerate(datasets_config, 1):
    dataset_name = config['name']
    file_path = project_root / config['path']
    
    print(f"\n[{idx}/{len(datasets_config)}] Processing {dataset_name}...")
    print("=" * 80)
    
    dataset_results = {'status': 'FAILED', 'arima_status': 'SKIPPED', 'reorder_point': {'method': 'none'}}
    
    try:
        if not file_path.exists():
            print(f"  [SKIP] File not found: {file_path}")
            dataset_results['status'] = 'SKIPPED'
            dataset_results['error'] = f"File not found"
            results['summary']['skipped'] += 1
            results['datasets'][dataset_name] = dataset_results
            continue
        
        df = pd.read_csv(file_path)
        print(f"  [INFO] Loaded {len(df)} rows, {len(df.columns)} columns")
        
        if len(df) == 0:
            print(f"  [SKIP] Empty dataset")
            dataset_results['status'] = 'SKIPPED'
            results['summary']['skipped'] += 1
            results['datasets'][dataset_name] = dataset_results
            continue
        
        date_col = find_date_column(df)
        if date_col and date_col in df.columns:
            df['date'] = pd.to_datetime(df[date_col], errors='coerce')
            df = df.dropna(subset=['date']).sort_values('date').reset_index(drop=True)
            print(f"  [OK] Using date column: {date_col}")
            if len(df) == 0:
                print(f"  [WARN] No valid dates found after parsing")
                dataset_results['status'] = 'SKIPPED'
                dataset_results['error'] = 'No valid dates after parsing'
                results['summary']['skipped'] += 1
                results['datasets'][dataset_name] = dataset_results
                continue
        else:
            print("  [WARN] No date column found, creating synthetic dates from index")
            # Create synthetic dates starting from a reasonable date
            start_date = datetime(2020, 1, 1)
            df['date'] = pd.date_range(start=start_date, periods=len(df), freq='D')
            df['date'] = pd.to_datetime(df['date'])
        
        value_col = find_value_column(df)
        if not value_col:
            print("  [WARN] No suitable numeric columns found, skipping")
            dataset_results['status'] = 'SKIPPED'
            dataset_results['error'] = 'No suitable numeric columns'
            results['summary']['skipped'] += 1
            results['datasets'][dataset_name] = dataset_results
            continue
        
        df['value'] = pd.to_numeric(df[value_col], errors='coerce')
        df = df.dropna(subset=['value'])
        df['value'] = df['value'].clip(lower=0)
        print(f"  [OK] Using value column: {value_col}")
        
        if len(df) < 30:
            print(f"  [WARN] Insufficient data after preprocessing ({len(df)} rows), need 30+")
            dataset_results['status'] = 'SKIPPED'
            dataset_results['error'] = f'Insufficient data: {len(df)} rows (need 30+)'
            results['summary']['skipped'] += 1
            results['datasets'][dataset_name] = dataset_results
            continue
        
        # Check if value column has variation
        if df['value'].std() == 0:
            print(f"  [WARN] Value column has no variation (constant values), skipping")
            dataset_results['status'] = 'SKIPPED'
            dataset_results['error'] = 'Value column has no variation'
            results['summary']['skipped'] += 1
            results['datasets'][dataset_name] = dataset_results
            continue
        
        # Prepare time series - handle duplicates intelligently
        df_ts = df[['date', 'value']].copy()
        
        # Check for duplicate dates
        duplicate_dates = df_ts['date'].duplicated().sum()
        if duplicate_dates > 0:
            print(f"  [INFO] Found {duplicate_dates} duplicate dates, aggregating by mean")
            # Remove duplicate dates by taking mean
            df_ts = df_ts.groupby('date')['value'].mean().reset_index()
        
        # Set date as index and resample to daily frequency
        df_ts = df_ts.set_index('date').sort_index()
        
        # Resample to daily frequency, forward fill missing days
        try:
            df_ts = df_ts.asfreq('D', method='ffill')
        except Exception as e:
            print(f"  [WARN] Error resampling to daily frequency: {e}, using original frequency")
        
        # Fill any remaining NaN values
        df_ts = df_ts.ffill().bfill()
        df_ts = df_ts.reset_index().rename(columns={'index': 'date'})
        df_ts = df_ts.dropna()
        
        if len(df_ts) < 30:
            print(f"  [WARN] Insufficient data after time series preparation ({len(df_ts)} rows, need 30+)")
            dataset_results['status'] = 'SKIPPED'
            dataset_results['error'] = f'Insufficient data after TS prep: {len(df_ts)} rows'
            results['summary']['skipped'] += 1
            results['datasets'][dataset_name] = dataset_results
            continue
        
        train_size = int(len(df_ts) * 0.8)
        train_df = df_ts.iloc[:train_size].copy()
        test_df = df_ts.iloc[train_size:].copy()
        
        print(f"  [OK] Train: {len(train_df)} rows, Test: {len(test_df)} rows")
        print(f"  [OK] Value stats: Mean={df_ts['value'].mean():.2f}, Std={df_ts['value'].std():.2f}")
        
        # ARIMA Model
        print("\n  Training ARIMA model...")
        if ARIMAModel and len(train_df) >= 30:
            try:
                arima_instance = ARIMAModel(order=(1, 1, 1))
                fit_result = arima_instance.fit(train_df, date_col='date', value_col='value')
                
                if fit_result.get('status') != 'SUCCESS':
                    raise ValueError(f"ARIMA fit failed: {fit_result.get('error', 'Unknown error')}")
                
                forecast_periods = min(len(test_df), 30)
                arima_forecast_result = arima_instance.predict(periods=forecast_periods)
                
                # Handle both DataFrame and array returns
                if isinstance(arima_forecast_result, pd.DataFrame):
                    arima_forecast_df = arima_forecast_result
                    forecast_values = arima_forecast_df['yhat'].values
                else:
                    # Convert array to DataFrame
                    forecast_values = np.array(arima_forecast_result).flatten()
                    arima_forecast_df = pd.DataFrame({
                        'yhat': forecast_values,
                        'yhat_lower': forecast_values * 0.9,
                        'yhat_upper': forecast_values * 1.1
                    })
                
                test_values = test_df['value'].iloc[:forecast_periods].values
                arima_metrics = calculate_metrics(pd.Series(test_values), pd.Series(forecast_values))
                
                print(f"    [OK] ARIMA Metrics: MAPE={arima_metrics.get('mape', np.nan):.2f}%, "
                      f"MAE={arima_metrics.get('mae', np.nan):.2f}, "
                      f"RMSE={arima_metrics.get('rmse', np.nan):.2f}, "
                      f"R2={arima_metrics.get('r2', np.nan):.3f}")
                
                forecast_path = output_base / 'forecasts' / f"{dataset_name}_arima_forecast.csv"
                forecast_path.parent.mkdir(parents=True, exist_ok=True)
                arima_forecast_df.to_csv(forecast_path, index=False)
                print(f"    [OK] Forecast saved: {len(arima_forecast_df)} periods")
                
                dataset_results['arima_status'] = 'SUCCESS'
                dataset_results['arima_metrics'] = arima_metrics
                dataset_results['arima_forecast_path'] = str(forecast_path)
            except Exception as e:
                print(f"    [WARN] ARIMA failed: {e}")
                dataset_results['arima_status'] = 'FAILED'
                dataset_results['arima_error'] = str(e)
        else:
            print("    [WARN] ARIMA not available or insufficient data")
        
        # Reorder Point
        print("\n  Calculating reorder point...")
        if ReorderPointCalculator:
            try:
                recent_data = train_df['value'].tail(30)
                avg_demand = recent_data.mean()
                demand_std = recent_data.std()
                if np.isnan(avg_demand) or avg_demand <= 0:
                    avg_demand = train_df['value'].mean()
                if np.isnan(demand_std) or demand_std <= 0:
                    demand_std = avg_demand * 0.1
                
                lead_time = 14
                rp_calculator = ReorderPointCalculator()
                safety_result = rp_calculator.calculate_with_uncertainty(
                    demand_mean=avg_demand, demand_std=demand_std,
                    lead_time_mean=lead_time, lead_time_std=lead_time * 0.1, service_level=0.95
                )
                safety_stock = safety_result.get('safety_stock', 0)
                reorder_point = rp_calculator.calculate(avg_demand, lead_time, safety_stock)
                
                print(f"    [OK] Reorder Point: {reorder_point:.2f}")
                print(f"    [OK] Safety Stock: {safety_stock:.2f}")
                print(f"    [OK] Avg Daily Demand: {avg_demand:.2f}")
                
                dataset_results['reorder_point'] = {
                    'reorder_point': float(reorder_point),
                    'safety_stock': float(safety_stock),
                    'expected_demand_lt': float(avg_demand * lead_time),
                    'avg_daily_demand': float(avg_demand),
                    'lead_time_days': lead_time,
                    'service_level': 0.95,
                    'method': 'uncertainty_based'
                }
            except Exception as e:
                print(f"    [WARN] Reorder point failed: {e}")
                dataset_results['reorder_point']['status'] = 'FAILED'
                dataset_results['reorder_point']['error'] = str(e)
        else:
            print("    [WARN] ReorderPointCalculator not available")
        
        # Save processed data
        processed_path = output_base / 'processed_data' / f"{dataset_name}_processed.csv"
        processed_path.parent.mkdir(parents=True, exist_ok=True)
        df_ts.to_csv(processed_path, index=False)
        
        dataset_results['status'] = 'SUCCESS'
        dataset_results['rows_total'] = len(df)
        dataset_results['rows_train'] = len(train_df)
        dataset_results['rows_test'] = len(test_df)
        dataset_results['value_column'] = value_col
        dataset_results['value_mean'] = float(df_ts['value'].mean())
        dataset_results['value_std'] = float(df_ts['value'].std())
        dataset_results['processed_data_path'] = str(processed_path)
        
        results['summary']['successful'] += 1
        print(f"\n  [OK] {dataset_name} completed successfully")
        
    except Exception as e:
        print(f"\n  [ERROR] Error processing {dataset_name}: {e}")
        import traceback
        traceback.print_exc()
        dataset_results['error'] = str(e)
        results['summary']['failed'] += 1
    
    results['summary']['processed'] += 1
    results['datasets'][dataset_name] = dataset_results

# Final summary
results['end_time'] = datetime.now().isoformat()
results['summary']['success_rate'] = (
    results['summary']['successful'] / results['summary']['total_datasets'] 
    if results['summary']['total_datasets'] > 0 else 0
)

# Collect failed/skipped datasets with reasons
failed_datasets = []
skipped_datasets = []
for name, data in results['datasets'].items():
    if isinstance(data, dict):
        if data.get('status') == 'FAILED':
            failed_datasets.append({
                'name': name,
                'error': data.get('error', 'Unknown error')
            })
        elif data.get('status') == 'SKIPPED':
            skipped_datasets.append({
                'name': name,
                'error': data.get('error', 'Unknown reason')
            })

results['summary']['failed_datasets'] = failed_datasets
results['summary']['skipped_datasets'] = skipped_datasets

print("\n" + "=" * 80)
print("PHASE 3 COMPLETE PROCESSING FINISHED")
print("=" * 80)
print(f"[OK] Total datasets: {results['summary']['total_datasets']}")
print(f"[OK] Processed: {results['summary']['processed']}")
print(f"[OK] Successful: {results['summary']['successful']}")
print(f"[OK] Failed: {results['summary']['failed']}")
print(f"[OK] Skipped: {results['summary']['skipped']}")
print(f"[OK] Success rate: {results['summary']['success_rate']*100:.1f}%")

# Calculate aggregate metrics
arima_successful = [ds for ds in results['datasets'].values() 
                   if isinstance(ds, dict) and ds.get('arima_status') == 'SUCCESS' and 'arima_metrics' in ds]
if arima_successful:
    mape_values = [ds['arima_metrics'].get('mape', np.nan) 
                   for ds in arima_successful if not np.isnan(ds['arima_metrics'].get('mape', np.nan))]
    if mape_values:
        avg_mape = np.mean(mape_values)
        median_mape = np.median(mape_values)
        min_mape = np.min(mape_values)
        max_mape = np.max(mape_values)
        print(f"[OK] Average ARIMA MAPE: {avg_mape:.2f}% ({len(arima_successful)} models)")
        print(f"[OK] MAPE Range: {min_mape:.2f}% - {max_mape:.2f}% (Median: {median_mape:.2f}%)")

# Print skipped datasets summary
if skipped_datasets:
    print(f"\n[INFO] Skipped Datasets ({len(skipped_datasets)}):")
    for ds in skipped_datasets:
        print(f"  - {ds['name']}: {ds['error']}")

# Print failed datasets summary
if failed_datasets:
    print(f"\n[WARN] Failed Datasets ({len(failed_datasets)}):")
    for ds in failed_datasets:
        print(f"  - {ds['name']}: {ds['error']}")

# Save results
reports_path = output_base / 'reports' / 'phase_3_complete_results.json'
reports_path.parent.mkdir(parents=True, exist_ok=True)
with open(reports_path, 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2, default=str)
print(f"[OK] Results saved to: {reports_path}")
print("=" * 80)
