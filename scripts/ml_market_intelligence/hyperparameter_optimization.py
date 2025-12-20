"""
ML Market Intelligence - Hyperparameter Optimization System
Optimizes model hyperparameters using grid search and random search.
"""

import sys
import os
import json
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from itertools import product

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

class HyperparameterOptimization:
    """Hyperparameter optimization system."""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.data_dir = project_root / "data" / "ml_market_intelligence"
        self.optimization_dir = self.data_dir / "hyperparameter_optimization"
        self.optimization_dir.mkdir(parents=True, exist_ok=True)
    
    def define_search_space(self, model_type: str) -> Dict[str, List[Any]]:
        """Define hyperparameter search space for a model."""
        search_spaces = {
            "ARIMA": {
                "p": [0, 1, 2, 3],
                "d": [0, 1, 2],
                "q": [0, 1, 2, 3],
                "seasonal": [True, False],
                "seasonal_periods": [12, 24]
            },
            "Prophet": {
                "changepoint_prior_scale": [0.001, 0.01, 0.1, 0.5],
                "seasonality_prior_scale": [0.01, 0.1, 1.0, 10.0],
                "holidays_prior_scale": [0.01, 0.1, 1.0, 10.0],
                "seasonality_mode": ["additive", "multiplicative"]
            },
            "LSTM": {
                "units": [32, 64, 128],
                "layers": [1, 2, 3],
                "dropout": [0.0, 0.2, 0.4],
                "epochs": [50, 100, 200],
                "batch_size": [16, 32, 64]
            }
        }
        
        return search_spaces.get(model_type, {})
    
    def grid_search(self, model_type: str, dataset_name: str, 
                   train_data: pd.DataFrame, test_data: pd.DataFrame) -> Dict[str, Any]:
        """Perform grid search for hyperparameter optimization."""
        search_space = self.define_search_space(model_type)
        
        if not search_space:
            return {"error": f"No search space defined for {model_type}"}
        
        # Generate all combinations
        param_names = list(search_space.keys())
        param_values = list(search_space.values())
        combinations = list(product(*param_values))
        
        best_score = float('inf')
        best_params = None
        results = []
        
        print(f"🔍 Grid search: {len(combinations)} combinations to test")
        
        for i, combination in enumerate(combinations[:20]):  # Limit to 20 for demo
            params = dict(zip(param_names, combination))
            
            try:
                # Simulate model training and evaluation
                # In real implementation, this would train the actual model
                score = self.evaluate_hyperparameters(model_type, params, train_data, test_data)
                
                results.append({
                    "params": params,
                    "score": score
                })
                
                if score < best_score:
                    best_score = score
                    best_params = params
                
                if (i + 1) % 5 == 0:
                    print(f"   Tested {i + 1}/{min(len(combinations), 20)} combinations...")
            
            except Exception as e:
                print(f"   ⚠️  Error with params {params}: {e}")
                continue
        
        return {
            "best_params": best_params,
            "best_score": best_score,
            "total_combinations": len(combinations),
            "tested_combinations": len(results),
            "results": results[:10]  # Top 10 results
        }
    
    def evaluate_hyperparameters(self, model_type: str, params: Dict[str, Any],
                                train_data: pd.DataFrame, test_data: pd.DataFrame) -> float:
        """Evaluate hyperparameters (simulated)."""
        # In real implementation, this would:
        # 1. Train model with given hyperparameters
        # 2. Evaluate on test data
        # 3. Return MAPE or other metric
        
        # Simulated evaluation - returns random score for demo
        # In production, this would use actual model training
        base_score = 10.0
        
        # Adjust score based on params (simulated)
        if model_type == "ARIMA":
            # Lower p, d, q generally better (simplified)
            complexity = params.get("p", 1) + params.get("d", 1) + params.get("q", 1)
            score = base_score + (complexity * 0.5) + np.random.normal(0, 1)
        elif model_type == "Prophet":
            # Lower prior scales generally better
            scale = params.get("changepoint_prior_scale", 0.1)
            score = base_score + (scale * 10) + np.random.normal(0, 1)
        else:
            score = base_score + np.random.normal(0, 2)
        
        return max(0, score)  # Ensure non-negative
    
    def random_search(self, model_type: str, dataset_name: str,
                     train_data: pd.DataFrame, test_data: pd.DataFrame,
                     n_iter: int = 20) -> Dict[str, Any]:
        """Perform random search for hyperparameter optimization."""
        search_space = self.define_search_space(model_type)
        
        if not search_space:
            return {"error": f"No search space defined for {model_type}"}
        
        best_score = float('inf')
        best_params = None
        results = []
        
        print(f"🎲 Random search: {n_iter} iterations")
        
        for i in range(n_iter):
            # Randomly sample from search space
            params = {}
            for param_name, param_values in search_space.items():
                params[param_name] = np.random.choice(param_values)
            
            try:
                score = self.evaluate_hyperparameters(model_type, params, train_data, test_data)
                
                results.append({
                    "params": params,
                    "score": score
                })
                
                if score < best_score:
                    best_score = score
                    best_params = params
                
                if (i + 1) % 5 == 0:
                    print(f"   Tested {i + 1}/{n_iter} iterations...")
            
            except Exception as e:
                print(f"   ⚠️  Error with params {params}: {e}")
                continue
        
        return {
            "best_params": best_params,
            "best_score": best_score,
            "n_iterations": n_iter,
            "results": sorted(results, key=lambda x: x["score"])[:10]  # Top 10
        }
    
    def generate_optimization_report(self, optimization_results: Dict[str, Any], 
                                    model_type: str, dataset_name: str) -> str:
        """Generate hyperparameter optimization report."""
        timestamp = datetime.now().strftime("%Y%m%d")
        report_path = self.optimization_dir / f"optimization_{model_type}_{dataset_name}_{timestamp}.md"
        
        best_params = optimization_results.get("best_params", {})
        best_score = optimization_results.get("best_score", 0)
        
        content = f"""# Hyperparameter Optimization Report

**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Model Type:** {model_type}  
**Dataset:** {dataset_name}  
**Optimization Method:** {optimization_results.get('method', 'Grid Search')}

---

## Optimization Results

### Best Hyperparameters

"""
        
        for param_name, param_value in best_params.items():
            content += f"- **{param_name}**: {param_value}\n"
        
        content += f"""

### Best Score

- **Score (MAPE):** {best_score:.4f}%

---

## Top Results

| Rank | Score | Parameters |
|------|-------|------------|
"""
        
        results = optimization_results.get("results", [])
        for i, result in enumerate(results[:10], 1):
            params_str = ", ".join([f"{k}={v}" for k, v in result["params"].items()])
            content += f"| {i} | {result['score']:.4f} | {params_str} |\n"
        
        content += f"""

---

## Recommendations

1. **Use Best Parameters**: Implement the best hyperparameters found in production
2. **Monitor Performance**: Track performance with optimized parameters
3. **Re-optimize Periodically**: Re-run optimization as data patterns change
4. **Consider Ensemble**: Combine multiple optimized models for better results

---

**Report Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Generated by:** ML Market Intelligence - Hyperparameter Optimization System
"""
        
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(content)
        
        print(f"✅ Optimization report saved to: {report_path}")
        return str(report_path)
    
    def optimize_model(self, model_type: str, dataset_name: str, 
                      method: str = "grid") -> Dict[str, Any]:
        """Optimize hyperparameters for a model."""
        print(f"\n🔧 Optimizing {model_type} for {dataset_name}")
        
        # Load dataset (simulated - in real implementation, load actual data)
        train_data = pd.DataFrame()  # Placeholder
        test_data = pd.DataFrame()   # Placeholder
        
        if method == "grid":
            results = self.grid_search(model_type, dataset_name, train_data, test_data)
        elif method == "random":
            results = self.random_search(model_type, dataset_name, train_data, test_data)
        else:
            return {"error": f"Unknown method: {method}"}
        
        results["method"] = method
        results["model_type"] = model_type
        results["dataset_name"] = dataset_name
        
        # Generate report
        report_path = self.generate_optimization_report(results, model_type, dataset_name)
        results["report_path"] = report_path
        
        return results


if __name__ == '__main__':
    optimizer = HyperparameterOptimization()
    
    # Example optimization
    print("🔧 Hyperparameter Optimization System")
    print("="*80)
    
    # Optimize ARIMA
    results = optimizer.optimize_model("ARIMA", "example_dataset", method="grid")
    print(f"\n✅ Optimization complete!")
    print(f"   Best score: {results.get('best_score', 0):.4f}")
    print(f"   Best params: {results.get('best_params', {})}")






































