"""
ML Market Intelligence - A/B Testing System
Compares models using statistical significance testing.
"""

import sys
import os
import json
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from scipy import stats

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

class ABTestingSystem:
    """A/B testing system for model comparison."""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.data_dir = project_root / "data" / "ml_market_intelligence"
        self.ab_testing_dir = self.data_dir / "ab_testing"
        self.ab_testing_dir.mkdir(parents=True, exist_ok=True)
        self.significance_level = 0.05
    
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
    
    def extract_metrics_for_comparison(self, results: Dict[str, Any]) -> Dict[str, Dict[str, List[float]]]:
        """Extract metrics for A/B testing comparison."""
        model_metrics = {}
        
        for phase_name, phase_data in results.items():
            datasets = phase_data.get("datasets", {})
            
            if isinstance(datasets, dict):
                for dataset_name, ds in datasets.items():
                    if ds.get("status") == "SUCCESS":
                        for metric_key in ["arima_metrics", "prophet_metrics", "metrics"]:
                            if metric_key in ds:
                                model_metrics_data = ds[metric_key]
                                if isinstance(model_metrics_data, dict):
                                    model_name = metric_key.replace("_metrics", "").upper()
                                    
                                    if model_name not in model_metrics:
                                        model_metrics[model_name] = {
                                            "mape": [],
                                            "mae": [],
                                            "rmse": [],
                                            "r2": []
                                        }
                                    
                                    mape = model_metrics_data.get("mape")
                                    mae = model_metrics_data.get("mae")
                                    rmse = model_metrics_data.get("rmse")
                                    r2 = model_metrics_data.get("r2")
                                    
                                    if mape is not None:
                                        model_metrics[model_name]["mape"].append(mape)
                                    if mae is not None:
                                        model_metrics[model_name]["mae"].append(mae)
                                    if rmse is not None:
                                        model_metrics[model_name]["rmse"].append(rmse)
                                    if r2 is not None:
                                        model_metrics[model_name]["r2"].append(r2)
        
        return model_metrics
    
    def perform_t_test(self, group_a: List[float], group_b: List[float], metric_name: str) -> Dict[str, Any]:
        """Perform t-test between two groups."""
        if len(group_a) < 2 or len(group_b) < 2:
            return {
                "error": "Insufficient data for t-test",
                "statistic": None,
                "p_value": None,
                "significant": False
            }
        
        try:
            # Perform t-test
            statistic, p_value = stats.ttest_ind(group_a, group_b)
            
            # Calculate means
            mean_a = np.mean(group_a)
            mean_b = np.mean(group_b)
            
            # Determine which is better based on metric
            if metric_name in ["mape", "mae", "rmse"]:
                # Lower is better
                better = "A" if mean_a < mean_b else "B"
                improvement = ((mean_b - mean_a) / mean_b * 100) if mean_b > 0 else 0
            else:  # r2
                # Higher is better
                better = "A" if mean_a > mean_b else "B"
                improvement = ((mean_a - mean_b) / abs(mean_b) * 100) if mean_b != 0 else 0
            
            return {
                "statistic": float(statistic),
                "p_value": float(p_value),
                "significant": p_value < self.significance_level,
                "mean_a": float(mean_a),
                "mean_b": float(mean_b),
                "better": better,
                "improvement": float(improvement),
                "sample_size_a": len(group_a),
                "sample_size_b": len(group_b)
            }
        except Exception as e:
            return {
                "error": str(e),
                "statistic": None,
                "p_value": None,
                "significant": False
            }
    
    def compare_models(self, model_metrics: Dict[str, Dict[str, List[float]]]) -> Dict[str, Any]:
        """Compare all models using A/B testing."""
        comparisons = {}
        models = list(model_metrics.keys())
        
        for i, model_a in enumerate(models):
            for model_b in models[i+1:]:
                comparison_key = f"{model_a}_vs_{model_b}"
                comparisons[comparison_key] = {}
                
                for metric_name in ["mape", "mae", "rmse", "r2"]:
                    group_a = model_metrics[model_a].get(metric_name, [])
                    group_b = model_metrics[model_b].get(metric_name, [])
                    
                    if len(group_a) > 0 and len(group_b) > 0:
                        test_result = self.perform_t_test(group_a, group_b, metric_name)
                        comparisons[comparison_key][metric_name] = test_result
        
        return comparisons
    
    def generate_ab_test_report(self, comparisons: Dict[str, Any], model_metrics: Dict[str, Dict[str, List[float]]]):
        """Generate A/B testing report."""
        timestamp = datetime.now().strftime("%Y%m%d")
        report_path = self.ab_testing_dir / f"ab_testing_report_{timestamp}.md"
        
        content = f"""# A/B Testing Report - Model Comparison

**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Significance Level:** {self.significance_level} (α = {self.significance_level * 100}%)  
**Test Method:** Independent t-test

---

## Executive Summary

This report presents statistical comparisons between different machine learning models using A/B testing methodology. Models are compared across multiple metrics to determine if performance differences are statistically significant.

### Key Findings

"""
        
        # Count significant differences
        significant_count = 0
        total_comparisons = 0
        
        for comparison_key, metrics in comparisons.items():
            for metric_name, result in metrics.items():
                if isinstance(result, dict) and result.get("significant", False):
                    significant_count += 1
                if isinstance(result, dict) and "p_value" in result:
                    total_comparisons += 1
        
        content += f"- **Total Comparisons:** {total_comparisons}\n"
        content += f"- **Statistically Significant Differences:** {significant_count}\n"
        content += f"- **Significance Rate:** {(significant_count/total_comparisons*100):.1f}% if total > 0 else 0%)\n"
        
        content += f"""

---

## Model Comparison Results

"""
        
        for comparison_key, metrics in comparisons.items():
            models = comparison_key.split("_vs_")
            content += f"\n### {models[0]} vs {models[1]}\n\n"
            
            content += "| Metric | Model A Mean | Model B Mean | Better | Improvement | p-value | Significant |\n"
            content += "|--------|--------------|--------------|--------|-------------|---------|-------------|\n"
            
            for metric_name, result in metrics.items():
                if isinstance(result, dict) and "p_value" in result:
                    mean_a = result.get("mean_a", 0)
                    mean_b = result.get("mean_b", 0)
                    better = result.get("better", "N/A")
                    improvement = result.get("improvement", 0)
                    p_value = result.get("p_value", 1.0)
                    significant = "✅ Yes" if result.get("significant", False) else "❌ No"
                    
                    content += f"| {metric_name.upper()} | {mean_a:.4f} | {mean_b:.4f} | {better} | "
                    content += f"{improvement:+.2f}% | {p_value:.4f} | {significant} |\n"
        
        # Summary statistics
        content += f"""

---

## Model Performance Summary

"""
        
        for model_name, metrics in model_metrics.items():
            content += f"\n### {model_name}\n\n"
            content += "| Metric | Mean | Median | Std Dev | Count |\n"
            content += "|--------|------|--------|---------|-------|\n"
            
            for metric_name, values in metrics.items():
                if len(values) > 0:
                    mean_val = np.mean(values)
                    median_val = np.median(values)
                    std_val = np.std(values)
                    count = len(values)
                    
                    content += f"| {metric_name.upper()} | {mean_val:.4f} | {median_val:.4f} | "
                    content += f"{std_val:.4f} | {count} |\n"
        
        content += f"""

---

## Statistical Interpretation

### Significance Level

- **α = {self.significance_level * 100}%**: We reject the null hypothesis if p-value < {self.significance_level}
- **Null Hypothesis (H₀)**: No difference between models
- **Alternative Hypothesis (H₁)**: Models have different performance

### Interpretation Guide

- **p-value < {self.significance_level}**: Statistically significant difference
- **p-value >= {self.significance_level}**: No statistically significant difference
- **Better**: Indicates which model performs better for that metric
- **Improvement**: Percentage improvement of better model

---

## Recommendations

Based on A/B testing results:

1. **Use statistically significant results** to make model selection decisions
2. **Consider multiple metrics** when comparing models
3. **Account for sample size** - larger samples provide more reliable results
4. **Consider practical significance** in addition to statistical significance

---

**Report Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Generated by:** ML Market Intelligence - A/B Testing System
"""
        
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(content)
        
        # Save JSON data
        json_path = self.ab_testing_dir / f"ab_testing_results_{timestamp}.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "significance_level": self.significance_level,
                "comparisons": comparisons,
                "model_metrics": {k: {m: v for m, v in metrics.items()} for k, metrics in model_metrics.items()}
            }, f, indent=2, ensure_ascii=False, default=str)
        
        print(f"✅ A/B testing report saved to: {report_path}")
        return str(report_path)
    
    def run_ab_testing(self):
        """Run complete A/B testing analysis."""
        print("\n" + "="*80)
        print("🧪 A/B TESTING SYSTEM")
        print("="*80)
        
        # Load results
        print("📊 Loading results from all phases...")
        results = self.load_all_results()
        
        if not results:
            print("⚠️  No results found. Please run phases 1-3 first.")
            return None
        
        # Extract metrics
        print("📈 Extracting metrics for comparison...")
        model_metrics = self.extract_metrics_for_comparison(results)
        
        if len(model_metrics) < 2:
            print("⚠️  Need at least 2 models for A/B testing.")
            return None
        
        # Perform comparisons
        print("🔬 Performing statistical tests...")
        comparisons = self.compare_models(model_metrics)
        
        # Generate report
        print("📝 Generating A/B testing report...")
        report_path = self.generate_ab_test_report(comparisons, model_metrics)
        
        print("\n✅ A/B testing analysis complete!")
        print(f"📊 Compared {len(model_metrics)} models")
        print(f"📁 Report: {report_path}")
        
        return {
            "comparisons": comparisons,
            "report_path": report_path
        }


if __name__ == '__main__':
    ab_test = ABTestingSystem()
    ab_test.run_ab_testing()






































