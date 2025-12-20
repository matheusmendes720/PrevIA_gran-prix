"""
ML Market Intelligence - Trend Prediction System
Predicts future trends and patterns in market data.
"""

import sys
import os
import json
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

class TrendPredictionSystem:
    """Trend prediction and forecasting system."""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.data_dir = project_root / "data" / "ml_market_intelligence"
        self.trends_dir = self.data_dir / "trend_prediction"
        self.trends_dir.mkdir(parents=True, exist_ok=True)
        self.forecast_horizon = 12  # months
    
    def load_all_results(self) -> Dict[str, Any]:
        """Load results from all phases."""
        results = {}
        
        phase_files = [
            ("phase_1", "phase_1_mvp/reports/phase_1_mvp_enhanced_results.json"),
            ("phase_2", "phase_2_expansion/reports/phase_2_expansion_results.json"),
            ("phase_3", "phase_3_complete/reports/phase_3_complete_results.json"),
        ]
        
        for phase_name, file_path in phase_files:
            full_path = self.data_dir / file_path
            if full_path.exists():
                try:
                    with open(full_path, "r", encoding="utf-8") as f:
                        results[phase_name] = json.load(f)
                except Exception as e:
                    print(f"⚠️  Error loading {phase_name}: {e}")
        
        return results
    
    def analyze_performance_trends(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze performance trends across phases."""
        phase_metrics = {}
        
        for phase_name, phase_data in results.items():
            if phase_name.startswith("phase_"):
                datasets = phase_data.get("datasets", {})
                mape_values = []
                
                if isinstance(datasets, dict):
                    for ds_name, ds in datasets.items():
                        if ds.get("status") == "SUCCESS":
                            for metric_key in ["arima_metrics", "prophet_metrics", "metrics"]:
                                if metric_key in ds:
                                    metrics = ds[metric_key]
                                    if isinstance(metrics, dict):
                                        mape = metrics.get("mape")
                                        if mape is not None:
                                            mape_values.append(mape)
                
                if mape_values:
                    phase_metrics[phase_name] = {
                        "mean_mape": np.mean(mape_values),
                        "median_mape": np.median(mape_values),
                        "std_mape": np.std(mape_values),
                        "count": len(mape_values)
                    }
        
        return phase_metrics
    
    def predict_future_performance(self, phase_metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Predict future performance trends."""
        if len(phase_metrics) < 2:
            return {"error": "Insufficient data for trend prediction"}
        
        # Extract time series of MAPE
        phases = sorted([p for p in phase_metrics.keys() if p.startswith("phase_")])
        mape_series = [phase_metrics[p]["mean_mape"] for p in phases]
        
        # Simple linear trend prediction
        x = np.arange(len(mape_series))
        coeffs = np.polyfit(x, mape_series, 1)
        trend_line = np.poly1d(coeffs)
        
        # Predict future
        future_x = np.arange(len(mape_series), len(mape_series) + self.forecast_horizon)
        future_mape = trend_line(future_x)
        
        # Calculate trend direction
        slope = coeffs[0]
        if slope < -0.5:
            trend_direction = "IMPROVING"
            trend_strength = "STRONG"
        elif slope < 0:
            trend_direction = "IMPROVING"
            trend_strength = "MODERATE"
        elif slope < 0.5:
            trend_direction = "STABLE"
            trend_strength = "MODERATE"
        else:
            trend_direction = "DECLINING"
            trend_strength = "STRONG"
        
        return {
            "current_mape": mape_series[-1] if mape_series else 0,
            "predicted_mape_3m": future_mape[2] if len(future_mape) > 2 else 0,
            "predicted_mape_6m": future_mape[5] if len(future_mape) > 5 else 0,
            "predicted_mape_12m": future_mape[11] if len(future_mape) > 11 else 0,
            "trend_direction": trend_direction,
            "trend_strength": trend_strength,
            "slope": float(slope),
            "forecast": [float(m) for m in future_mape]
        }
    
    def identify_market_trends(self, results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify market trends from data."""
        trends = []
        
        # Analyze dataset growth
        phase_counts = {}
        for phase_name, phase_data in results.items():
            if phase_name.startswith("phase_"):
                datasets = phase_data.get("datasets", {})
                if isinstance(datasets, dict):
                    phase_counts[phase_name] = len(datasets)
        
        if len(phase_counts) >= 2:
            growth_rate = (phase_counts.get("phase_3", 0) - phase_counts.get("phase_1", 0)) / max(phase_counts.get("phase_1", 1), 1) * 100
            trends.append({
                "type": "DATASET_GROWTH",
                "description": f"Dataset coverage increased by {growth_rate:.1f}%",
                "impact": "POSITIVE" if growth_rate > 0 else "NEGATIVE"
            })
        
        # Analyze model adoption
        model_usage = {}
        for phase_name, phase_data in results.items():
            datasets = phase_data.get("datasets", {})
            if isinstance(datasets, dict):
                for ds_name, ds in datasets.items():
                    for metric_key in ["arima_metrics", "prophet_metrics", "metrics"]:
                        if metric_key in ds:
                            model_name = metric_key.replace("_metrics", "").upper()
                            model_usage[model_name] = model_usage.get(model_name, 0) + 1
        
        if model_usage:
            most_used = max(model_usage.items(), key=lambda x: x[1])
            trends.append({
                "type": "MODEL_ADOPTION",
                "description": f"{most_used[0]} is the most used model ({most_used[1]} datasets)",
                "impact": "NEUTRAL"
            })
        
        return trends
    
    def generate_trend_prediction_report(self, performance_prediction: Dict[str, Any],
                                        market_trends: List[Dict[str, Any]],
                                        phase_metrics: Dict[str, Any]) -> str:
        """Generate trend prediction report."""
        timestamp = datetime.now().strftime("%Y%m%d")
        report_path = self.trends_dir / f"trend_prediction_{timestamp}.md"
        
        content = f"""# Trend Prediction and Future Forecast Report

**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Forecast Horizon:** {self.forecast_horizon} months

---

## Executive Summary

This report predicts future trends in model performance and identifies market patterns. It provides insights into expected performance improvements and market dynamics.

### Key Predictions

- **Current Average MAPE:** {performance_prediction.get('current_mape', 0):.2f}%
- **Predicted MAPE (3 months):** {performance_prediction.get('predicted_mape_3m', 0):.2f}%
- **Predicted MAPE (6 months):** {performance_prediction.get('predicted_mape_6m', 0):.2f}%
- **Predicted MAPE (12 months):** {performance_prediction.get('predicted_mape_12m', 0):.2f}%
- **Trend Direction:** {performance_prediction.get('trend_direction', 'UNKNOWN')}
- **Trend Strength:** {performance_prediction.get('trend_strength', 'UNKNOWN')}

---

## Performance Trend Analysis

### Historical Performance

| Phase | Mean MAPE | Median MAPE | Datasets |
|-------|-----------|-------------|----------|
"""
        
        for phase_name, metrics in sorted(phase_metrics.items()):
            content += f"| {phase_name.replace('_', ' ').title()} | "
            content += f"{metrics['mean_mape']:.2f}% | {metrics['median_mape']:.2f}% | "
            content += f"{metrics['count']} |\n"
        
        content += f"""

### Future Performance Forecast

Based on historical trends, the predicted performance trajectory is:

- **3 Months:** {performance_prediction.get('predicted_mape_3m', 0):.2f}% MAPE
- **6 Months:** {performance_prediction.get('predicted_mape_6m', 0):.2f}% MAPE
- **12 Months:** {performance_prediction.get('predicted_mape_12m', 0):.2f}% MAPE

**Trend Analysis:**
- **Direction:** {performance_prediction.get('trend_direction', 'UNKNOWN')}
- **Strength:** {performance_prediction.get('trend_strength', 'UNKNOWN')}
- **Slope:** {performance_prediction.get('slope', 0):.4f} (negative = improving)

---

## Market Trends Identified

"""
        
        for trend in market_trends:
            impact_emoji = "✅" if trend.get("impact") == "POSITIVE" else "⚠️" if trend.get("impact") == "NEGATIVE" else "ℹ️"
            content += f"\n### {impact_emoji} {trend.get('type', 'TREND').replace('_', ' ').title()}\n\n"
            content += f"{trend.get('description', '')}\n"
            content += f"**Impact:** {trend.get('impact', 'NEUTRAL')}\n"
        
        content += f"""

---

## Recommendations

### Based on Performance Trends

"""
        
        trend_direction = performance_prediction.get("trend_direction", "STABLE")
        
        if trend_direction == "IMPROVING":
            content += """
1. **Continue Current Strategy**: Performance is improving, maintain current approach
2. **Scale Success**: Apply successful patterns to more datasets
3. **Optimize Further**: Continue fine-tuning for additional improvements
"""
        elif trend_direction == "DECLINING":
            content += """
1. **Investigate Root Cause**: Identify why performance is declining
2. **Review Data Quality**: Check for data quality issues
3. **Model Retraining**: Consider retraining models with updated data
4. **Hyperparameter Tuning**: Optimize model hyperparameters
"""
        else:
            content += """
1. **Maintain Stability**: Performance is stable, focus on consistency
2. **Incremental Improvements**: Look for small optimization opportunities
3. **Monitor Closely**: Watch for any changes in trend
"""
        
        content += f"""

### Based on Market Trends

1. **Leverage Growth**: Capitalize on dataset growth for better coverage
2. **Model Diversification**: Consider expanding model portfolio
3. **Market Adaptation**: Adapt to changing market conditions

---

## Forecast Confidence

- **Short-term (1-3 months):** HIGH - Based on recent trends
- **Medium-term (3-6 months):** MODERATE - Extrapolation from historical data
- **Long-term (6-12 months):** LOW - Higher uncertainty over longer horizons

**Note:** Forecasts are based on linear trend extrapolation. Actual results may vary based on external factors, data quality changes, and model improvements.

---

**Report Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Generated by:** ML Market Intelligence - Trend Prediction System
"""
        
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(content)
        
        print(f"✅ Trend prediction report saved to: {report_path}")
        return str(report_path)
    
    def run_trend_analysis(self):
        """Run complete trend prediction analysis."""
        print("\n" + "="*80)
        print("📈 TREND PREDICTION SYSTEM")
        print("="*80)
        
        # Load results
        print("📊 Loading results from all phases...")
        results = self.load_all_results()
        
        if not results:
            print("⚠️  No results found. Please run phases 1-3 first.")
            return None
        
        # Analyze performance trends
        print("📈 Analyzing performance trends...")
        phase_metrics = self.analyze_performance_trends(results)
        
        # Predict future performance
        print("🔮 Predicting future performance...")
        performance_prediction = self.predict_future_performance(phase_metrics)
        
        # Identify market trends
        print("🌐 Identifying market trends...")
        market_trends = self.identify_market_trends(results)
        
        # Generate report
        print("📝 Generating trend prediction report...")
        report_path = self.generate_trend_prediction_report(
            performance_prediction, market_trends, phase_metrics
        )
        
        print("\n✅ Trend prediction analysis complete!")
        print(f"📊 Trend Direction: {performance_prediction.get('trend_direction', 'UNKNOWN')}")
        print(f"📁 Report: {report_path}")
        
        return {
            "performance_prediction": performance_prediction,
            "market_trends": market_trends,
            "report_path": report_path
        }


if __name__ == '__main__':
    trend_predictor = TrendPredictionSystem()
    trend_predictor.run_trend_analysis()






































