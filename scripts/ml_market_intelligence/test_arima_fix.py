"""Test script to validate ARIMA model fix"""
import sys
from pathlib import Path
import pandas as pd
import numpy as np
import importlib.util

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# Import directly to avoid circular imports
spec = importlib.util.spec_from_file_location(
    "arima_model",
    project_root / "backend" / "services" / "ml_models" / "arima_model.py"
)
arima_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(arima_module)
ARIMAModel = arima_module.ARIMAModel

# Create test data
dates = pd.date_range('2020-01-01', periods=50, freq='D')
data = pd.DataFrame({
    'date': dates,
    'value': np.random.randn(50).cumsum() + 100
})

print("Testing ARIMA Model Fix...")
print("=" * 60)

# Test model initialization
print("\n1. Testing model initialization...")
model = ARIMAModel(order=(1, 1, 1))
print("[OK] Model initialized successfully")

# Test model fitting
print("\n2. Testing model fitting...")
result = model.fit(data, date_col='date', value_col='value')
print(f"Fit result: {result['status']}")

if result['status'] == 'SUCCESS':
    print("[OK] Model fitted successfully")
    
    # Test forecast generation
    print("\n3. Testing forecast generation...")
    forecast = model.predict(periods=10)
    print(f"Forecast shape: {forecast.shape}")
    print(f"Forecast columns: {list(forecast.columns)}")
    
    # Verify required columns exist
    required_columns = ['ds', 'yhat', 'yhat_lower', 'yhat_upper']
    missing_columns = [col for col in required_columns if col not in forecast.columns]
    
    if missing_columns:
        print(f"[ERROR] Missing columns: {missing_columns}")
        sys.exit(1)
    else:
        print("[OK] All required columns present")
    
    # Verify forecast is DataFrame
    if isinstance(forecast, pd.DataFrame):
        print("[OK] Forecast is a DataFrame")
    else:
        print(f"[ERROR] Forecast is not a DataFrame, it's {type(forecast)}")
        sys.exit(1)
    
    # Verify forecast has correct number of rows
    if len(forecast) == 10:
        print("[OK] Forecast has correct number of rows")
    else:
        print(f"[ERROR] Forecast has {len(forecast)} rows, expected 10")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("SUCCESS: ARIMA model fix validated!")
    print("=" * 60)
    print("\nForecast preview:")
    print(forecast.head())
    
else:
    print(f"[ERROR] Model fitting failed: {result.get('error', 'Unknown error')}")
    sys.exit(1)

