"""
ML Market Intelligence - Model Benchmarking System
Compares performance across all models and datasets.
"""

import sys
import os
import json
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from scripts.ml_market_intelligence.custom_report_template import CustomReportWriter

class ModelBenchmarking:
    """Comprehensive model benchmarking and comparison system."""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.data_dir = project_root / "data" / "ml_market_intelligence"
        self.output_dir = self.data_dir / "benchmarking"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.viz_dir = self.output_dir / "visualizations"
        self.viz_dir.mkdir(parents=True, exist_ok=True)
        self.report_writer = CustomReportWriter()
    
    def load_all_results(self):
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
    
    def extract_model_metrics(self, results):
        """Extract model performance metrics from results."""
        all_metrics = []
        
        for phase_name, phase_data in results.items():
            datasets = phase_data.get("datasets", {})
            
            # Handle both dict and list formats
            if isinstance(datasets, dict):
                for dataset_name, dataset_info in datasets.items():
                    status = dataset_info.get("status", "unknown")
                    
                    # Extract metrics from different possible structures
                    # Try arima_metrics, prophet_metrics, or metrics
                    for metric_key in ["arima_metrics", "prophet_metrics", "metrics"]:
                        if metric_key in dataset_info:
                            model_metrics = dataset_info[metric_key]
                            if isinstance(model_metrics, dict):
                                model_name = metric_key.replace("_metrics", "").upper()
                                all_metrics.append({
                                    "phase": phase_name,
                                    "dataset": dataset_name,
                                    "model": model_name,
                                    "mape": model_metrics.get("mape", np.nan),
                                    "mae": model_metrics.get("mae", np.nan),
                                    "rmse": model_metrics.get("rmse", np.nan),
                                    "r2": model_metrics.get("r2", np.nan),
                                    "status": status
                                })
                    
                    # Also check if metrics is a dict with model names as keys
                    if "metrics" in dataset_info and isinstance(dataset_info["metrics"], dict):
                        for model_name, model_metrics in dataset_info["metrics"].items():
                            if isinstance(model_metrics, dict):
                                all_metrics.append({
                                    "phase": phase_name,
                                    "dataset": dataset_name,
                                    "model": model_name,
                                    "mape": model_metrics.get("mape", np.nan),
                                    "mae": model_metrics.get("mae", np.nan),
                                    "rmse": model_metrics.get("rmse", np.nan),
                                    "r2": model_metrics.get("r2", np.nan),
                                    "status": status
                                })
            
            elif isinstance(datasets, list):
                # Handle list format
                for dataset_info in datasets:
                    if isinstance(dataset_info, dict):
                        dataset_name = dataset_info.get("dataset_name", "unknown")
                        metrics = dataset_info.get("metrics", {})
                        status = dataset_info.get("status", "unknown")
                        
                        for model_name, model_metrics in metrics.items():
                            if isinstance(model_metrics, dict):
                                all_metrics.append({
                                    "phase": phase_name,
                                    "dataset": dataset_name,
                                    "model": model_name,
                                    "mape": model_metrics.get("mape", np.nan),
                                    "mae": model_metrics.get("mae", np.nan),
                                    "rmse": model_metrics.get("rmse", np.nan),
                                    "r2": model_metrics.get("r2", np.nan),
                                    "status": status
                                })
        
        return pd.DataFrame(all_metrics)
    
    def calculate_model_rankings(self, df):
        """Calculate model performance rankings."""
        rankings = {}
        
        # Filter successful predictions
        successful = df[df["status"] == "SUCCESS"].copy()
        
        if len(successful) == 0:
            return rankings
        
        # Group by model
        model_stats = successful.groupby("model").agg({
            "mape": ["mean", "median", "std", "count"],
            "mae": ["mean", "median"],
            "rmse": ["mean", "median"],
            "r2": ["mean", "median"]
        }).round(4)
        
        # Calculate composite score (lower MAPE, MAE, RMSE = better; higher R² = better)
        model_stats["composite_score"] = (
            (1 / (1 + model_stats[("mape", "mean")])) * 0.4 +
            (1 / (1 + model_stats[("mae", "mean")])) * 0.2 +
            (1 / (1 + model_stats[("rmse", "mean")])) * 0.2 +
            model_stats[("r2", "mean")] * 0.2
        )
        
        # Rank models
        rankings_df = model_stats.sort_values("composite_score", ascending=False)
        
        return {
            "by_composite_score": rankings_df.to_dict("index"),
            "by_mape": successful.groupby("model")["mape"].mean().sort_values().to_dict(),
            "by_mae": successful.groupby("model")["mae"].mean().sort_values().to_dict(),
            "by_rmse": successful.groupby("model")["rmse"].mean().sort_values().to_dict(),
            "by_r2": successful.groupby("model")["r2"].mean().sort_values(ascending=False).to_dict(),
        }
    
    def create_benchmark_visualizations(self, df, rankings):
        """Create benchmarking visualizations."""
        successful = df[df["status"] == "SUCCESS"].copy()
        
        if len(successful) == 0:
            return []
        
        viz_files = []
        
        # 1. Model Performance Comparison
        plt.figure(figsize=(14, 8))
        model_mape = successful.groupby("model")["mape"].mean().sort_values()
        plt.barh(model_mape.index, model_mape.values)
        plt.xlabel("Mean MAPE (%)")
        plt.title("Model Performance Comparison (Lower is Better)")
        plt.tight_layout()
        viz1_path = self.viz_dir / "model_performance_comparison.png"
        plt.savefig(viz1_path, dpi=300, bbox_inches="tight")
        plt.close()
        viz_files.append(viz1_path)
        
        # 2. Model Distribution Box Plot
        plt.figure(figsize=(14, 8))
        successful_pivot = successful.pivot_table(
            values="mape", index="dataset", columns="model"
        )
        successful_pivot.boxplot()
        plt.ylabel("MAPE (%)")
        plt.title("MAPE Distribution by Model")
        plt.xticks(rotation=45)
        plt.tight_layout()
        viz2_path = self.viz_dir / "model_mape_distribution.png"
        plt.savefig(viz2_path, dpi=300, bbox_inches="tight")
        plt.close()
        viz_files.append(viz2_path)
        
        # 3. Metrics Correlation Heatmap
        plt.figure(figsize=(10, 8))
        metrics_corr = successful[["mape", "mae", "rmse", "r2"]].corr()
        sns.heatmap(metrics_corr, annot=True, fmt=".2f", cmap="coolwarm", center=0)
        plt.title("Metrics Correlation Matrix")
        plt.tight_layout()
        viz3_path = self.viz_dir / "metrics_correlation.png"
        plt.savefig(viz3_path, dpi=300, bbox_inches="tight")
        plt.close()
        viz_files.append(viz3_path)
        
        # 4. Model Success Rate
        plt.figure(figsize=(12, 6))
        model_counts = df.groupby(["model", "status"]).size().unstack(fill_value=0)
        model_counts_pct = model_counts.div(model_counts.sum(axis=1), axis=0) * 100
        model_counts_pct.plot(kind="bar", stacked=True)
        plt.ylabel("Percentage (%)")
        plt.title("Model Success Rate by Status")
        plt.xticks(rotation=45)
        plt.legend(title="Status")
        plt.tight_layout()
        viz4_path = self.viz_dir / "model_success_rate.png"
        plt.savefig(viz4_path, dpi=300, bbox_inches="tight")
        plt.close()
        viz_files.append(viz4_path)
        
        return viz_files
    
    def generate_benchmark_report(self, df, rankings, viz_files):
        """Generate comprehensive benchmarking report."""
        timestamp = datetime.now().strftime("%Y%m%d")
        
        successful = df[df["status"] == "SUCCESS"].copy()
        
        # Calculate relative paths for visualizations
        viz_relative = []
        for viz_file in viz_files:
            rel_path = os.path.relpath(viz_file, self.output_dir)
            viz_relative.append(rel_path.replace("\\", "/"))
        
        content = f"""# Model Benchmarking Report

**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Total Models Evaluated:** {df['model'].nunique()}  
**Total Datasets:** {df['dataset'].nunique()}  
**Successful Predictions:** {len(successful)}  
**Success Rate:** {(len(successful)/len(df)*100):.1f}%

---

## Executive Summary

This report provides a comprehensive comparison of all machine learning models used in the ML Market Intelligence pipeline. Models are evaluated across multiple metrics including MAPE, MAE, RMSE, and R².

### Key Findings

- **Best Overall Model:** {list(rankings['by_composite_score'].keys())[0] if rankings.get('by_composite_score') else 'N/A'}
- **Best MAPE:** {list(rankings['by_mape'].keys())[0] if rankings.get('by_mape') else 'N/A'} ({rankings['by_mape'][list(rankings['by_mape'].keys())[0]]:.2f}%)
- **Best R²:** {list(rankings['by_r2'].keys())[0] if rankings.get('by_r2') else 'N/A'} ({rankings['by_r2'][list(rankings['by_r2'].keys())[0]]:.4f})

---

## Model Performance Rankings

### By Composite Score

The composite score combines MAPE (40%), MAE (20%), RMSE (20%), and R² (20%) into a single metric.

"""
        
        if rankings.get("by_composite_score"):
            content += "| Rank | Model | Composite Score | Mean MAPE | Mean R² |\n"
            content += "|------|-------|----------------|-----------|----------|\n"
            for rank, (model, stats) in enumerate(list(rankings["by_composite_score"].items())[:10], 1):
                mape_mean = stats.get(("mape", "mean"), 0)
                r2_mean = stats.get(("r2", "mean"), 0)
                composite = stats.get("composite_score", 0)
                content += f"| {rank} | {model} | {composite:.4f} | {mape_mean:.2f}% | {r2_mean:.4f} |\n"
        
        content += f"""

### By MAPE (Mean Absolute Percentage Error)

Lower MAPE indicates better accuracy.

"""
        
        if rankings.get("by_mape"):
            content += "| Rank | Model | Mean MAPE (%) |\n"
            content += "|------|-------|---------------|\n"
            for rank, (model, mape) in enumerate(list(rankings["by_mape"].items())[:10], 1):
                content += f"| {rank} | {model} | {mape:.2f}% |\n"
        
        content += f"""

---

## Visualizations

### Model Performance Comparison

![Model Performance Comparison]({viz_relative[0] if len(viz_relative) > 0 else ''})

### MAPE Distribution by Model

![MAPE Distribution]({viz_relative[1] if len(viz_relative) > 1 else ''})

### Metrics Correlation

![Metrics Correlation]({viz_relative[2] if len(viz_relative) > 2 else ''})

### Model Success Rate

![Model Success Rate]({viz_relative[3] if len(viz_relative) > 3 else ''})

---

## Detailed Statistics

### Model Performance Summary

"""
        
        if len(successful) > 0:
            model_summary = successful.groupby("model").agg({
                "mape": ["mean", "median", "std", "min", "max"],
                "mae": ["mean", "median"],
                "rmse": ["mean", "median"],
                "r2": ["mean", "median"],
                "dataset": "count"
            }).round(4)
            
            # Convert to list of dicts for _format_table
            model_summary_reset = model_summary.reset_index()
            table_data = []
            for _, row in model_summary_reset.iterrows():
                row_dict = {"Model": row["model"]}
                for col in model_summary.columns:
                    col_name = f"{col[0]}_{col[1]}"
                    row_dict[col_name] = row[col]
                table_data.append(row_dict)
            
            # Format as simple table
            if table_data:
                headers = list(table_data[0].keys())
                content += "| " + " | ".join(headers) + " |\n"
                content += "| " + " | ".join(["---"] * len(headers)) + " |\n"
                for row in table_data:
                    values = [str(row.get(h, "")) for h in headers]
                    content += "| " + " | ".join(values) + " |\n"
                content += "\n"
        
        content += f"""

---

## Recommendations

### Best Model Selection

1. **For High Accuracy Requirements:** Use {list(rankings['by_mape'].keys())[0] if rankings.get('by_mape') else 'N/A'} (lowest MAPE)
2. **For Balanced Performance:** Use {list(rankings['by_composite_score'].keys())[0] if rankings.get('by_composite_score') else 'N/A'} (best composite score)
3. **For Interpretability:** Consider ARIMA for its statistical foundation
4. **For Complex Patterns:** Consider LSTM for non-linear relationships

### Model Ensemble Strategy

Consider combining top-performing models using ensemble methods to leverage the strengths of each model.

---

**Report Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Generated by:** ML Market Intelligence - Model Benchmarking System
"""
        
        # Save report
        report_path = self.output_dir / f"model_benchmarking_report_{timestamp}.md"
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(content)
        
        # Save data
        df.to_csv(self.output_dir / f"benchmarking_data_{timestamp}.csv", index=False)
        
        # Save rankings JSON
        rankings_json = {}
        for key, value in rankings.items():
            if isinstance(value, dict):
                rankings_json[key] = {k: (v if not isinstance(v, dict) else {str(k2): v2 for k2, v2 in v.items()}) for k, v in value.items()}
        
        with open(self.output_dir / f"model_rankings_{timestamp}.json", "w", encoding="utf-8") as f:
            json.dump(rankings_json, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Benchmarking report saved to: {report_path}")
        
        return {
            "report_path": str(report_path),
            "data_path": str(self.output_dir / f"benchmarking_data_{timestamp}.csv"),
            "rankings_path": str(self.output_dir / f"model_rankings_{timestamp}.json"),
            "visualizations": [str(v) for v in viz_files]
        }
    
    def run_benchmarking(self):
        """Execute complete benchmarking process."""
        print("\n" + "="*80)
        print("🔬 MODEL BENCHMARKING SYSTEM")
        print("="*80)
        
        # Load results
        print("📊 Loading results from all phases...")
        results = self.load_all_results()
        
        if not results:
            print("⚠️  No results found. Please run phases 1-3 first.")
            return None
        
        # Extract metrics
        print("📈 Extracting model metrics...")
        df = self.extract_model_metrics(results)
        
        if len(df) == 0:
            print("⚠️  No metrics found in results.")
            return None
        
        # Calculate rankings
        print("🏆 Calculating model rankings...")
        rankings = self.calculate_model_rankings(df)
        
        # Create visualizations
        print("📊 Creating visualizations...")
        viz_files = self.create_benchmark_visualizations(df, rankings)
        
        # Generate report
        print("📝 Generating benchmarking report...")
        report_info = self.generate_benchmark_report(df, rankings, viz_files)
        
        print("\n✅ Model benchmarking complete!")
        return report_info


if __name__ == '__main__':
    benchmarker = ModelBenchmarking()
    benchmarker.run_benchmarking()

