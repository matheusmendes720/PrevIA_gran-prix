"""
ARIMA Model for Time Series Forecasting
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, Tuple
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import adfuller
import warnings
warnings.filterwarnings('ignore')


class ARIMAModel:
    """
    ARIMA Model wrapper for time series forecasting
    """
    
    def __init__(self, order: Tuple[int, int, int] = (1, 1, 1)):
        """
        Initialize ARIMA model
        
        Args:
            order: ARIMA order (p, d, q)
        """
        self.order = order
        self.model = None
        self.fitted_model = None
        self.is_fitted = False
        
    def _check_stationarity(self, series: pd.Series) -> bool:
        """
        Check if time series is stationary using Augmented Dickey-Fuller test
        
        Args:
            series: Time series to check
            
        Returns:
            True if stationary, False otherwise
        """
        try:
            result = adfuller(series.dropna())
            return result[1] <= 0.05  # p-value <= 0.05 means stationary
        except Exception:
            return False
    
    def _auto_differencing(self, series: pd.Series, max_diff: int = 2) -> Tuple[pd.Series, int]:
        """
        Automatically determine the differencing order
        
        Args:
            series: Time series
            max_diff: Maximum differencing order to try
            
        Returns:
            Tuple of (differenced series, differencing order)
        """
        if self._check_stationarity(series):
            return series, 0
        
        for d in range(1, max_diff + 1):
            diff_series = series.diff(d).dropna()
            if len(diff_series) > 10 and self._check_stationarity(diff_series):
                return diff_series, d
        
        # If still not stationary, return with d=1 as default
        return series.diff(1).dropna(), 1
    
    def fit(self, data: pd.DataFrame, date_col: str = 'date', value_col: str = 'value') -> Dict[str, Any]:
        """
        Fit ARIMA model to data
        
        Args:
            data: DataFrame with date and value columns
            date_col: Name of date column
            value_col: Name of value column
            
        Returns:
            Dictionary with fit results
        """
        try:
            # Prepare data
            df = data.copy()
            if date_col in df.columns:
                df[date_col] = pd.to_datetime(df[date_col])
                df = df.set_index(date_col).sort_index()
            
            if value_col not in df.columns:
                # Try to find value column
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                if len(numeric_cols) > 0:
                    value_col = numeric_cols[0]
                else:
                    raise ValueError(f"Value column '{value_col}' not found in data")
            
            series = df[value_col].dropna()
            
            if len(series) < 10:
                raise ValueError(f"Insufficient data: {len(series)} observations (minimum 10 required)")
            
            # Auto-determine differencing if needed
            # For now, use the order provided in __init__
            p, d, q = self.order
            
            # Fit model
            self.model = ARIMA(series, order=(p, d, q))
            self.fitted_model = self.model.fit()
            self.is_fitted = True
            
            return {
                'status': 'SUCCESS',
                'order': self.order,
                'aic': self.fitted_model.aic,
                'bic': self.fitted_model.bic,
                'n_observations': len(series)
            }
            
        except Exception as e:
            self.is_fitted = False
            return {
                'status': 'ERROR',
                'error': str(e)
            }
    
    def predict(self, periods: int = 30, start: Optional[str] = None, 
                end: Optional[str] = None, include_history: bool = False) -> pd.DataFrame:
        """
        Generate predictions from fitted ARIMA model
        
        Args:
            periods: Number of periods to forecast
            start: Start date for forecast (optional)
            end: End date for forecast (optional)
            include_history: Whether to include historical data
            
        Returns:
            DataFrame with columns: yhat, yhat_lower, yhat_upper, ds (date)
        """
        if not self.is_fitted or self.fitted_model is None:
            raise ValueError("Model must be fitted before making predictions. Call fit() first.")
        
        try:
            # Generate forecast
            forecast_result = self.fitted_model.forecast(steps=periods)
            
            # Get confidence intervals
            try:
                conf_int = self.fitted_model.get_forecast(steps=periods).conf_int()
                lower = conf_int.iloc[:, 0].values
                upper = conf_int.iloc[:, 1].values
            except Exception:
                # If confidence intervals fail, use forecast ± 10%
                forecast_values = forecast_result.values if hasattr(forecast_result, 'values') else np.array(forecast_result)
                std = np.std(forecast_values) if len(forecast_values) > 1 else abs(forecast_values[0]) * 0.1
                lower = forecast_values - 1.96 * std
                upper = forecast_values + 1.96 * std
            
            # Convert forecast_result to numpy array if needed
            if hasattr(forecast_result, 'values'):
                forecast_values = forecast_result.values
            elif isinstance(forecast_result, np.ndarray):
                forecast_values = forecast_result
            elif hasattr(forecast_result, 'to_numpy'):
                forecast_values = forecast_result.to_numpy()
            else:
                # Try to convert to array
                forecast_values = np.array(forecast_result)
            
            # Ensure forecast_values is 1D
            if forecast_values.ndim > 1:
                forecast_values = forecast_values.flatten()
            
            # Ensure lower and upper are 1D arrays
            if isinstance(lower, pd.Series):
                lower = lower.values
            if isinstance(upper, pd.Series):
                upper = upper.values
            
            lower = np.array(lower).flatten()
            upper = np.array(upper).flatten()
            
            # Generate dates
            if start:
                start_date = pd.to_datetime(start)
            else:
                # Use last date from training data + 1 day
                if hasattr(self.fitted_model, 'model') and hasattr(self.fitted_model.model, 'data'):
                    last_date = self.fitted_model.model.data.dates[-1]
                    if isinstance(last_date, pd.Timestamp):
                        start_date = last_date + pd.Timedelta(days=1)
                    else:
                        start_date = pd.Timestamp.now()
                else:
                    start_date = pd.Timestamp.now()
            
            dates = pd.date_range(start=start_date, periods=periods, freq='D')
            
            # Create DataFrame with required columns
            result = pd.DataFrame({
                'ds': dates,
                'yhat': forecast_values,
                'yhat_lower': lower,
                'yhat_upper': upper
            })
            
            # Include history if requested
            if include_history and hasattr(self.fitted_model, 'fittedvalues'):
                try:
                    hist_values = self.fitted_model.fittedvalues
                    hist_dates = self.fitted_model.model.data.dates
                    
                    if isinstance(hist_values, pd.Series):
                        hist_values = hist_values.values
                    else:
                        hist_values = np.array(hist_values)
                    
                    hist_df = pd.DataFrame({
                        'ds': hist_dates,
                        'yhat': hist_values,
                        'yhat_lower': hist_values * 0.95,  # Approximate
                        'yhat_upper': hist_values * 1.05   # Approximate
                    })
                    
                    result = pd.concat([hist_df, result], ignore_index=True)
                except Exception:
                    pass  # Skip history if it fails
            
            return result
            
        except Exception as e:
            raise ValueError(f"Error generating ARIMA predictions: {str(e)}")
    
    def get_model_summary(self) -> Optional[str]:
        """
        Get model summary
        
        Returns:
            Model summary string or None
        """
        if self.fitted_model is None:
            return None
        
        try:
            return str(self.fitted_model.summary())
        except Exception:
            return None


# Create default instance
arima_model = ARIMAModel()
