"""
ML Market Intelligence - AutoML System
Automatically selects and optimizes the best model for each dataset.
"""

import sys
import os
import json
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

class AutoMLSystem:
    """Automated Machine Learning system for model selection."""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.data_dir = project_root / "data" / "ml_market_intelligence"
        self.automl_dir = self.data_dir / "automl"
        self.automl_dir.mkdir(parents=True, exist_ok=True)
        
        self.available_models = ["ARIMA", "Prophet", "LSTM"]
        self.metric_weights = {
            "mape": 0.4,  # Most important
            "mae": 0.2,
            "rmse": 0.2,
            "r2": 0.2
        }
    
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
    
    def extract_model_performance(self, results: Dict[str, Any]) -> pd.DataFrame:
        """Extract model performance metrics."""
        all_performance = []
        
        for phase_name, phase_data in results.items():
            datasets = phase_data.get("datasets", {})
            
            if isinstance(datasets, dict):
                for dataset_name, ds in datasets.items():
                    if ds.get("status") == "SUCCESS":
                        # Check for different model metrics
                        for metric_key in ["arima_metrics", "prophet_metrics", "metrics"]:
                            if metric_key in ds:
                                model_metrics = ds[metric_key]
                                if isinstance(model_metrics, dict):
                                    model_name = metric_key.replace("_metrics", "").upper()
                                    all_performance.append({
                                        "phase": phase_name,
                                        "dataset": dataset_name,
                                        "model": model_name,
                                        "mape": model_metrics.get("mape", np.nan),
                                        "mae": model_metrics.get("mae", np.nan),
                                        "rmse": model_metrics.get("rmse", np.nan),
                                        "r2": model_metrics.get("r2", np.nan)
                                    })
        
        return pd.DataFrame(all_performance)
    
    def calculate_model_score(self, row: pd.Series) -> float:
        """Calculate composite score for a model."""
        # Normalize metrics (lower is better for MAPE, MAE, RMSE; higher is better for R²)
        mape_score = 1 / (1 + row["mape"] / 100) if not np.isnan(row["mape"]) else 0
        mae_score = 1 / (1 + row["mae"] / 100) if not np.isnan(row["mae"]) else 0
        rmse_score = 1 / (1 + row["rmse"] / 100) if not np.isnan(row["rmse"]) else 0
        r2_score = max(0, row["r2"]) if not np.isnan(row["r2"]) else 0
        
        # Weighted composite score
        score = (
            mape_score * self.metric_weights["mape"] +
            mae_score * self.metric_weights["mae"] +
            rmse_score * self.metric_weights["rmse"] +
            r2_score * self.metric_weights["r2"]
        )
        
        return score
    
    def select_best_model_per_dataset(self, df: pd.DataFrame) -> Dict[str, str]:
        """Select best model for each dataset."""
        df = df.copy()
        df["score"] = df.apply(self.calculate_model_score, axis=1)
        
        best_models = {}
        
        for dataset in df["dataset"].unique():
            dataset_df = df[df["dataset"] == dataset]
            if len(dataset_df) > 0:
                best_row = dataset_df.loc[dataset_df["score"].idxmax()]
                best_models[dataset] = {
                    "model": best_row["model"],
                    "score": best_row["score"],
                    "mape": best_row["mape"],
                    "mae": best_row["mae"],
                    "rmse": best_row["rmse"],
                    "r2": best_row["r2"]
                }
        
        return best_models
    
    def recommend_model_for_new_dataset(self, dataset_characteristics: Dict[str, Any]) -> str:
        """Recommend model based on dataset characteristics."""
        # Simple rule-based recommendation
        data_points = dataset_characteristics.get("data_points", 0)
        has_seasonality = dataset_characteristics.get("has_seasonality", False)
        trend_type = dataset_characteristics.get("trend", "linear")
        noise_level = dataset_characteristics.get("noise_level", "medium")
        
        # Decision tree logic
        if data_points < 50:
            return "ARIMA"  # ARIMA works well with small datasets
        elif has_seasonality and data_points > 100:
            return "Prophet"  # Prophet excels with seasonality
        elif data_points > 200 and noise_level == "low":
            return "LSTM"  # LSTM for large, clean datasets
        else:
            return "ARIMA"  # Default to ARIMA
    
    def generate_automl_report(self, best_models: Dict[str, Dict], recommendations: Dict[str, Any]):
        """Generate AutoML recommendation report."""
        timestamp = datetime.now().strftime("%Y%m%d")
        report_path = self.automl_dir / f"automl_recommendations_{timestamp}.md"
        
        content = f"""# AutoML Recommendations Report

**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Total Datasets Analyzed:** {len(best_models)}

---

## Executive Summary

This report provides automated machine learning recommendations based on performance analysis across all datasets. The system has analyzed model performance and recommends the best model for each dataset.

### Key Findings

- **Datasets Analyzed:** {len(best_models)}
- **Models Evaluated:** {', '.join(self.available_models)}
- **Selection Criteria:** Composite score based on MAPE (40%), MAE (20%), RMSE (20%), R² (20%)

---

## Best Model Recommendations by Dataset

| Dataset | Recommended Model | Score | MAPE | MAE | RMSE | R² |
|---------|------------------|-------|------|-----|------|-----|
"""
        
        for dataset, model_info in sorted(best_models.items()):
            content += f"| {dataset} | {model_info['model']} | {model_info['score']:.4f} | "
            content += f"{model_info['mape']:.2f}% | {model_info['mae']:.2f} | "
            content += f"{model_info['rmse']:.2f} | {model_info['r2']:.4f} |\n"
        
        # Model usage statistics
        model_counts = {}
        for model_info in best_models.values():
            model = model_info["model"]
            model_counts[model] = model_counts.get(model, 0) + 1
        
        content += f"""

---

## Model Usage Statistics

"""
        
        for model, count in sorted(model_counts.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / len(best_models)) * 100
            content += f"- **{model}**: {count} datasets ({percentage:.1f}%)\n"
        
        content += f"""

---

## Recommendations for New Datasets

### Model Selection Guidelines

1. **ARIMA**: Best for small datasets (< 50 points) or when interpretability is important
2. **Prophet**: Best for datasets with clear seasonality and > 100 data points
3. **LSTM**: Best for large datasets (> 200 points) with low noise and complex patterns

### Decision Tree

```
Data Points < 50 → ARIMA
Data Points >= 50 AND Has Seasonality → Prophet
Data Points >= 200 AND Low Noise → LSTM
Otherwise → ARIMA (default)
```

---

## Implementation Notes

- Models are selected based on composite performance score
- Recommendations are based on historical performance analysis
- For new datasets, use the decision tree above
- Consider ensemble methods for critical forecasts

---

**Report Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Generated by:** ML Market Intelligence - AutoML System
"""
        
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(content)
        
        # Save JSON data
        json_path = self.automl_dir / f"automl_recommendations_{timestamp}.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "best_models": best_models,
                "model_usage": model_counts,
                "recommendations": recommendations
            }, f, indent=2, ensure_ascii=False)
        
        print(f"✅ AutoML report saved to: {report_path}")
        return str(report_path)
    
    def run_automl_analysis(self):
        """Run complete AutoML analysis."""
        print("\n" + "="*80)
        print("🤖 AUTOML SYSTEM")
        print("="*80)
        
        # Load results
        print("📊 Loading results from all phases...")
        results = self.load_all_results()
        
        if not results:
            print("⚠️  No results found. Please run phases 1-3 first.")
            return None
        
        # Extract performance
        print("📈 Extracting model performance...")
        df = self.extract_model_performance(results)
        
        if len(df) == 0:
            print("⚠️  No performance data found.")
            return None
        
        # Select best models
        print("🏆 Selecting best models per dataset...")
        best_models = self.select_best_model_per_dataset(df)
        
        # Generate recommendations
        print("💡 Generating recommendations...")
        recommendations = {
            "decision_tree": "Use dataset characteristics to select model",
            "default_model": "ARIMA"
        }
        
        # Generate report
        print("📝 Generating AutoML report...")
        report_path = self.generate_automl_report(best_models, recommendations)
        
        print("\n✅ AutoML analysis complete!")
        print(f"📊 Analyzed {len(best_models)} datasets")
        print(f"📁 Report: {report_path}")
        
        return {
            "best_models": best_models,
            "report_path": report_path
        }


if __name__ == '__main__':
    automl = AutoMLSystem()
    automl.run_automl_analysis()






































