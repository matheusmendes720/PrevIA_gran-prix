"""
ML Market Intelligence - Business Metrics System
Calculates ROI, business impact, and financial metrics.
"""

import sys
import os
import json
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

class BusinessMetricsSystem:
    """Business metrics and ROI calculation system."""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.data_dir = project_root / "data" / "ml_market_intelligence"
        self.business_metrics_dir = self.data_dir / "business_metrics"
        self.business_metrics_dir.mkdir(parents=True, exist_ok=True)
        
        # Default business parameters
        self.default_params = {
            "inventory_holding_cost_percent": 0.25,  # 25% of value per year
            "stockout_cost_multiplier": 2.0,  # 2x the item value
            "forecast_accuracy_improvement_roi": 0.15,  # 15% ROI per 1% MAPE improvement
            "operational_efficiency_gain": 0.10  # 10% efficiency gain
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
    
    def calculate_inventory_savings(self, mape_improvement: float, avg_inventory_value: float = 100000) -> Dict[str, float]:
        """Calculate inventory cost savings from forecast accuracy improvement."""
        # Assume 1% MAPE improvement = 15% inventory cost reduction
        cost_reduction_percent = mape_improvement * self.default_params["forecast_accuracy_improvement_roi"]
        annual_savings = avg_inventory_value * (cost_reduction_percent / 100) * self.default_params["inventory_holding_cost_percent"]
        
        return {
            "mape_improvement": mape_improvement,
            "cost_reduction_percent": cost_reduction_percent,
            "annual_savings": annual_savings,
            "monthly_savings": annual_savings / 12
        }
    
    def calculate_stockout_reduction(self, mape_improvement: float, avg_item_value: float = 100) -> Dict[str, float]:
        """Calculate stockout cost reduction."""
        # Better forecasts reduce stockouts
        stockout_reduction_percent = mape_improvement * 0.1  # 10% reduction per 1% MAPE improvement
        stockout_cost_per_incident = avg_item_value * self.default_params["stockout_cost_multiplier"]
        annual_stockout_reduction = stockout_cost_per_incident * stockout_reduction_percent * 12  # Assume 12 incidents/year
        
        return {
            "stockout_reduction_percent": stockout_reduction_percent,
            "annual_cost_reduction": annual_stockout_reduction
        }
    
    def calculate_operational_efficiency(self, mape_improvement: float, base_operational_cost: float = 50000) -> Dict[str, float]:
        """Calculate operational efficiency gains."""
        efficiency_gain = mape_improvement * 0.01  # 1% efficiency per 1% MAPE improvement
        annual_savings = base_operational_cost * efficiency_gain
        
        return {
            "efficiency_gain_percent": efficiency_gain * 100,
            "annual_savings": annual_savings
        }
    
    def calculate_roi(self, total_savings: float, implementation_cost: float = 50000) -> Dict[str, float]:
        """Calculate ROI."""
        net_benefit = total_savings - implementation_cost
        roi_percent = (net_benefit / implementation_cost * 100) if implementation_cost > 0 else 0
        payback_period_months = (implementation_cost / (total_savings / 12)) if total_savings > 0 else float('inf')
        
        return {
            "total_savings": total_savings,
            "implementation_cost": implementation_cost,
            "net_benefit": net_benefit,
            "roi_percent": roi_percent,
            "payback_period_months": payback_period_months
        }
    
    def analyze_business_impact(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze overall business impact."""
        business_impact = {
            "datasets_analyzed": 0,
            "total_mape_improvement": 0,
            "inventory_savings": 0,
            "stockout_reduction": 0,
            "operational_efficiency": 0,
            "total_annual_savings": 0
        }
        
        all_mape = []
        
        for phase_name, phase_data in results.items():
            datasets = phase_data.get("datasets", {})
            
            if isinstance(datasets, dict):
                for dataset_name, ds in datasets.items():
                    if ds.get("status") == "SUCCESS":
                        business_impact["datasets_analyzed"] += 1
                        
                        for metric_key in ["arima_metrics", "prophet_metrics", "metrics"]:
                            if metric_key in ds:
                                model_metrics = ds[metric_key]
                                if isinstance(model_metrics, dict):
                                    mape = model_metrics.get("mape")
                                    if mape is not None:
                                        all_mape.append(mape)
        
        if len(all_mape) > 0:
            avg_mape = np.mean(all_mape)
            # Assume baseline MAPE of 25% (industry average)
            baseline_mape = 25.0
            mape_improvement = baseline_mape - avg_mape
            
            business_impact["average_mape"] = avg_mape
            business_impact["baseline_mape"] = baseline_mape
            business_impact["mape_improvement"] = max(0, mape_improvement)
            
            # Calculate savings
            inventory_savings = self.calculate_inventory_savings(mape_improvement)
            stockout_reduction = self.calculate_stockout_reduction(mape_improvement)
            operational_efficiency = self.calculate_operational_efficiency(mape_improvement)
            
            business_impact["inventory_savings"] = inventory_savings["annual_savings"]
            business_impact["stockout_reduction"] = stockout_reduction["annual_cost_reduction"]
            business_impact["operational_efficiency"] = operational_efficiency["annual_savings"]
            business_impact["total_annual_savings"] = (
                inventory_savings["annual_savings"] +
                stockout_reduction["annual_cost_reduction"] +
                operational_efficiency["annual_savings"]
            )
            
            # Calculate ROI
            roi = self.calculate_roi(business_impact["total_annual_savings"])
            business_impact["roi"] = roi
        
        return business_impact
    
    def generate_business_metrics_report(self, business_impact: Dict[str, Any]):
        """Generate business metrics report."""
        timestamp = datetime.now().strftime("%Y%m%d")
        report_path = self.business_metrics_dir / f"business_metrics_report_{timestamp}.md"
        
        content = f"""# Business Metrics and ROI Report

**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Analysis Period:** All Phases

---

## Executive Summary

This report quantifies the business impact and return on investment (ROI) of the ML Market Intelligence pipeline. It calculates financial benefits including inventory savings, stockout reduction, and operational efficiency gains.

### Key Business Metrics

- **Datasets Analyzed:** {business_impact.get('datasets_analyzed', 0)}
- **Average MAPE:** {business_impact.get('average_mape', 0):.2f}%
- **MAPE Improvement:** {business_impact.get('mape_improvement', 0):.2f}% (vs baseline)
- **Total Annual Savings:** ${business_impact.get('total_annual_savings', 0):,.2f}

---

## Financial Impact Analysis

### Inventory Cost Savings

Better forecast accuracy reduces inventory holding costs by minimizing excess inventory.

- **MAPE Improvement:** {business_impact.get('mape_improvement', 0):.2f}%
- **Annual Inventory Savings:** ${business_impact.get('inventory_savings', 0):,.2f}
- **Monthly Savings:** ${business_impact.get('inventory_savings', 0) / 12:,.2f}

### Stockout Cost Reduction

Improved forecasts reduce stockouts, minimizing lost sales and customer dissatisfaction.

- **Annual Stockout Cost Reduction:** ${business_impact.get('stockout_reduction', 0):,.2f}
- **Reduction Percentage:** {business_impact.get('mape_improvement', 0) * 0.1:.2f}%

### Operational Efficiency Gains

Better forecasts improve operational planning and resource allocation.

- **Efficiency Gain:** {business_impact.get('mape_improvement', 0) * 0.01:.2f}%
- **Annual Operational Savings:** ${business_impact.get('operational_efficiency', 0):,.2f}

---

## Return on Investment (ROI)

"""
        
        roi = business_impact.get("roi", {})
        if roi:
            content += f"""
- **Total Annual Savings:** ${roi.get('total_savings', 0):,.2f}
- **Implementation Cost:** ${roi.get('implementation_cost', 0):,.2f}
- **Net Benefit:** ${roi.get('net_benefit', 0):,.2f}
- **ROI:** {roi.get('roi_percent', 0):.2f}%
- **Payback Period:** {roi.get('payback_period_months', 0):.1f} months

"""
        
        content += f"""

---

## Business Value Breakdown

| Category | Annual Savings | Percentage |
|----------|---------------|------------|
| Inventory Cost Reduction | ${business_impact.get('inventory_savings', 0):,.2f} | {(business_impact.get('inventory_savings', 0) / business_impact.get('total_annual_savings', 1) * 100):.1f}% |
| Stockout Cost Reduction | ${business_impact.get('stockout_reduction', 0):,.2f} | {(business_impact.get('stockout_reduction', 0) / business_impact.get('total_annual_savings', 1) * 100):.1f}% |
| Operational Efficiency | ${business_impact.get('operational_efficiency', 0):,.2f} | {(business_impact.get('operational_efficiency', 0) / business_impact.get('total_annual_savings', 1) * 100):.1f}% |
| **Total** | **${business_impact.get('total_annual_savings', 0):,.2f}** | **100%** |

---

## Key Performance Indicators (KPIs)

### Forecast Accuracy

- **Current Average MAPE:** {business_impact.get('average_mape', 0):.2f}%
- **Industry Baseline:** {business_impact.get('baseline_mape', 0):.2f}%
- **Improvement:** {business_impact.get('mape_improvement', 0):.2f} percentage points

### Financial Performance

- **ROI:** {roi.get('roi_percent', 0):.2f}%
- **Payback Period:** {roi.get('payback_period_months', 0):.1f} months
- **Annual Savings:** ${business_impact.get('total_annual_savings', 0):,.2f}

---

## Recommendations

1. **Continue Investment**: The positive ROI justifies continued investment in ML forecasting
2. **Expand Coverage**: Apply forecasting to additional datasets for greater impact
3. **Optimize Models**: Further improve MAPE to increase savings
4. **Monitor Metrics**: Track business metrics regularly to measure ongoing impact

---

## Assumptions

- Baseline MAPE: 25% (industry average)
- Inventory holding cost: 25% of value per year
- Stockout cost: 2x item value
- Forecast accuracy improvement ROI: 15% per 1% MAPE improvement
- Operational efficiency gain: 10% base efficiency

---

**Report Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Generated by:** ML Market Intelligence - Business Metrics System
"""
        
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(content)
        
        # Save JSON data
        json_path = self.business_metrics_dir / f"business_metrics_{timestamp}.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(business_impact, f, indent=2, ensure_ascii=False, default=str)
        
        print(f"[OK] Business metrics report saved to: {report_path}")
        return str(report_path)
    
    def run_business_analysis(self):
        """Run complete business metrics analysis."""
        print("\n" + "="*80)
        print("[BUSINESS] BUSINESS METRICS SYSTEM")
        print("="*80)
        
        # Load results
        print("[LOAD] Loading results from all phases...")
        results = self.load_all_results()
        
        if not results:
            print("⚠️  No results found. Please run phases 1-3 first.")
            return None
        
        # Analyze business impact
        print("[ANALYZE] Analyzing business impact...")
        business_impact = self.analyze_business_impact(results)
        
        # Generate report
        print("[REPORT] Generating business metrics report...")
        report_path = self.generate_business_metrics_report(business_impact)
        
        print("\n[OK] Business metrics analysis complete!")
        print(f"[SAVINGS] Total Annual Savings: ${business_impact.get('total_annual_savings', 0):,.2f}")
        if business_impact.get("roi"):
            print(f"[ROI] ROI: {business_impact['roi'].get('roi_percent', 0):.2f}%")
        print(f"[FILE] Report: {report_path}")
        
        return {
            "business_impact": business_impact,
            "report_path": report_path
        }


if __name__ == '__main__':
    business = BusinessMetricsSystem()
    business.run_business_analysis()



