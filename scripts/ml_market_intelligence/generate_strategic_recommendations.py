"""
ML Market Intelligence - Strategic Recommendations System
Generates actionable strategic recommendations based on ML insights.
"""

import sys
import os
import json
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from scripts.ml_market_intelligence.custom_report_template import CustomReportWriter

class StrategicRecommendations:
    """Generates strategic recommendations based on ML analysis."""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.data_dir = project_root / "data" / "ml_market_intelligence"
        self.output_dir = self.data_dir / "strategic_recommendations"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.report_writer = CustomReportWriter()
    
    def load_all_data(self):
        """Load data from all phases and analyses."""
        data = {}
        
        # Load phase results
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
                        data[phase_name] = json.load(f)
                except Exception as e:
                    print(f"⚠️  Error loading {phase_name}: {e}")
        
        # Load market intelligence
        mi_path = self.data_dir / "phase_4_reports" / "market_intelligence" / "market_intelligence_analysis.json"
        if mi_path.exists():
            try:
                with open(mi_path, "r", encoding="utf-8") as f:
                    data["market_intelligence"] = json.load(f)
            except Exception as e:
                print(f"⚠️  Error loading market intelligence: {e}")
        
        return data
    
    def analyze_performance_trends(self, data):
        """Analyze performance trends across phases."""
        trends = {
            "improving": [],
            "declining": [],
            "stable": [],
            "insights": []
        }
        
        phase_mape = {}
        for phase_name, phase_data in data.items():
            if phase_name.startswith("phase_"):
                datasets = phase_data.get("datasets", {})
                mape_values = []
                
                # Handle dict format
                if isinstance(datasets, dict):
                    for dataset_name, ds in datasets.items():
                        # Check for arima_metrics, prophet_metrics, or metrics
                        for metric_key in ["arima_metrics", "prophet_metrics", "metrics"]:
                            if metric_key in ds:
                                model_metrics = ds[metric_key]
                                if isinstance(model_metrics, dict):
                                    mape = model_metrics.get("mape")
                                    if mape is not None:
                                        mape_values.append(mape)
                        # Also check if metrics is a dict with model names
                        if "metrics" in ds and isinstance(ds["metrics"], dict):
                            for model_metrics in ds["metrics"].values():
                                if isinstance(model_metrics, dict):
                                    mape = model_metrics.get("mape")
                                    if mape is not None:
                                        mape_values.append(mape)
                # Handle list format
                elif isinstance(datasets, list):
                    for ds in datasets:
                        if isinstance(ds, dict):
                            metrics = ds.get("metrics", {})
                            for model_metrics in metrics.values():
                                if isinstance(model_metrics, dict):
                                    mape = model_metrics.get("mape")
                                    if mape is not None:
                                        mape_values.append(mape)
                
                if mape_values:
                    phase_mape[phase_name] = {
                        "mean": np.mean(mape_values),
                        "median": np.median(mape_values),
                        "count": len(mape_values)
                    }
        
        # Identify trends
        phases = ["phase_1", "phase_2", "phase_3"]
        phase_means = [phase_mape.get(p, {}).get("mean", np.nan) for p in phases]
        
        if len([x for x in phase_means if not np.isnan(x)]) >= 2:
            if phase_means[2] < phase_means[0]:
                trends["improving"].append("Overall model performance improved from Phase 1 to Phase 3")
            elif phase_means[2] > phase_means[0]:
                trends["declining"].append("Model performance declined, may need optimization")
            else:
                trends["stable"].append("Model performance remained stable across phases")
        
        return trends
    
    def identify_opportunities(self, data):
        """Identify market opportunities and risks."""
        opportunities = []
        risks = []
        
        # Analyze market intelligence
        mi = data.get("market_intelligence", {})
        
        # Market size opportunities
        market_analysis = mi.get("market_overview", {})
        if market_analysis:
            opportunities.append({
                "category": "Market Expansion",
                "description": "Large addressable market with growth potential",
                "priority": "HIGH",
                "action": "Focus on high-growth segments identified in market analysis"
            })
        
        # Technology trends
        tech_trends = mi.get("technology_trends", {})
        if tech_trends:
            opportunities.append({
                "category": "Technology Innovation",
                "description": "Emerging technologies present new opportunities",
                "priority": "MEDIUM",
                "action": "Invest in R&D for emerging technologies"
            })
        
        # Performance risks
        phase_3 = data.get("phase_3", {})
        if phase_3:
            datasets = phase_3.get("datasets", {})
            high_mape_count = 0
            
            # Handle dict format
            if isinstance(datasets, dict):
                for dataset_name, ds in datasets.items():
                    if isinstance(ds, dict):
                        # Check for arima_metrics, prophet_metrics, or metrics
                        for metric_key in ["arima_metrics", "prophet_metrics", "metrics"]:
                            if metric_key in ds:
                                model_metrics = ds[metric_key]
                                if isinstance(model_metrics, dict) and model_metrics.get("mape", 0) > 20:
                                    high_mape_count += 1
                        # Also check if metrics is a dict with model names
                        if "metrics" in ds and isinstance(ds["metrics"], dict):
                            for model_metrics in ds["metrics"].values():
                                if isinstance(model_metrics, dict) and model_metrics.get("mape", 0) > 20:
                                    high_mape_count += 1
            # Handle list format
            elif isinstance(datasets, list):
                for ds in datasets:
                    if isinstance(ds, dict):
                        metrics = ds.get("metrics", {})
                        for model_metrics in metrics.values():
                            if isinstance(model_metrics, dict) and model_metrics.get("mape", 0) > 20:
                                high_mape_count += 1
            
            if high_mape_count > len(datasets) * 0.3:
                risks.append({
                    "category": "Model Accuracy",
                    "description": f"{high_mape_count} datasets with MAPE > 20%",
                    "priority": "HIGH",
                    "action": "Review and improve model training for high-error datasets"
                })
        
        return opportunities, risks
    
    def generate_inventory_recommendations(self, data):
        """Generate inventory optimization recommendations."""
        recommendations = []
        
        phase_3 = data.get("phase_3", {})
        if not phase_3:
            return recommendations
        
        datasets = phase_3.get("datasets", {})
        
        # Analyze reorder points
        high_variability = []
        low_accuracy = []
        
        # Handle dict format
        if isinstance(datasets, dict):
            for dataset_name, ds in datasets.items():
                if isinstance(ds, dict):
                    # Check for arima_metrics, prophet_metrics, or metrics
                    for metric_key in ["arima_metrics", "prophet_metrics", "metrics"]:
                        if metric_key in ds:
                            model_metrics = ds[metric_key]
                            if isinstance(model_metrics, dict):
                                mape = model_metrics.get("mape", 0)
                                if mape > 15:
                                    low_accuracy.append({
                                        "dataset": dataset_name,
                                        "model": metric_key.replace("_metrics", "").upper(),
                                        "mape": mape
                                    })
                    # Also check if metrics is a dict with model names
                    if "metrics" in ds and isinstance(ds["metrics"], dict):
                        for model_name, model_metrics in ds["metrics"].items():
                            if isinstance(model_metrics, dict):
                                mape = model_metrics.get("mape", 0)
                                if mape > 15:
                                    low_accuracy.append({
                                        "dataset": dataset_name,
                                        "model": model_name,
                                        "mape": mape
                                    })
        # Handle list format
        elif isinstance(datasets, list):
            for ds in datasets:
                if isinstance(ds, dict):
                    dataset_name = ds.get("dataset_name", "")
                    metrics = ds.get("metrics", {})
                    
                    # Check for high variability or low accuracy
                    for model_name, model_metrics in metrics.items():
                        if isinstance(model_metrics, dict):
                            mape = model_metrics.get("mape", 0)
                            if mape > 15:
                                low_accuracy.append({
                                    "dataset": dataset_name,
                                    "model": model_name,
                                    "mape": mape
                                })
        
        if low_accuracy:
            recommendations.append({
                "category": "Forecast Accuracy",
                "priority": "HIGH",
                "recommendation": "Improve forecast accuracy for better inventory optimization",
                "action_items": [
                    "Review data quality for low-accuracy datasets",
                    "Consider ensemble models for better predictions",
                    "Implement safety stock adjustments based on forecast uncertainty"
                ]
            })
        
        return recommendations
    
    def generate_technology_recommendations(self, data):
        """Generate technology and infrastructure recommendations."""
        recommendations = []
        
        # Model performance analysis
        phase_3 = data.get("phase_3", {})
        if phase_3:
            datasets = phase_3.get("datasets", {})
            
            # Count model usage
            model_usage = {}
            
            # Handle dict format
            if isinstance(datasets, dict):
                for dataset_name, ds in datasets.items():
                    if isinstance(ds, dict):
                        # Check for arima_metrics, prophet_metrics, or metrics
                        for metric_key in ["arima_metrics", "prophet_metrics", "metrics"]:
                            if metric_key in ds:
                                model_name = metric_key.replace("_metrics", "").upper()
                                model_usage[model_name] = model_usage.get(model_name, 0) + 1
                        # Also check if metrics is a dict with model names
                        if "metrics" in ds and isinstance(ds["metrics"], dict):
                            for model_name in ds["metrics"].keys():
                                model_usage[model_name] = model_usage.get(model_name, 0) + 1
            # Handle list format
            elif isinstance(datasets, list):
                for ds in datasets:
                    if isinstance(ds, dict):
                        metrics = ds.get("metrics", {})
                        for model_name in metrics.keys():
                            model_usage[model_name] = model_usage.get(model_name, 0) + 1
            
            # Recommend best models
            if model_usage:
                best_model = max(model_usage.items(), key=lambda x: x[1])
                recommendations.append({
                    "category": "Model Selection",
                    "priority": "MEDIUM",
                    "recommendation": f"Standardize on {best_model[0]} for most use cases",
                    "action_items": [
                        f"Use {best_model[0]} as primary forecasting model",
                        "Implement model ensemble for critical forecasts",
                        "Establish model performance monitoring"
                    ]
                })
        
        return recommendations
    
    def generate_market_recommendations(self, data):
        """Generate market strategy recommendations."""
        recommendations = []
        
        mi = data.get("market_intelligence", {})
        
        # Competitive analysis
        competitive = mi.get("competitive_landscape", {})
        if competitive:
            recommendations.append({
                "category": "Competitive Strategy",
                "priority": "HIGH",
                "recommendation": "Develop differentiated value proposition",
                "action_items": [
                    "Analyze competitor strengths and weaknesses",
                    "Identify unique market positioning",
                    "Focus on high-value customer segments"
                ]
            })
        
        # Regulatory impact
        regulatory = mi.get("regulatory_impact", {})
        if regulatory:
            recommendations.append({
                "category": "Regulatory Compliance",
                "priority": "MEDIUM",
                "recommendation": "Ensure compliance with regulatory requirements",
                "action_items": [
                    "Monitor regulatory changes",
                    "Update forecasting models for regulatory impacts",
                    "Maintain compliance documentation"
                ]
            })
        
        return recommendations
    
    def generate_report(self, trends, opportunities, risks, recommendations):
        """Generate comprehensive strategic recommendations report."""
        timestamp = datetime.now().strftime("%Y%m%d")
        
        content = f"""# Strategic Recommendations Report

**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Report Type:** Strategic Business Recommendations  
**Based on:** ML Market Intelligence Pipeline Analysis

---

## Executive Summary

This report provides actionable strategic recommendations based on comprehensive analysis of the ML Market Intelligence pipeline. Recommendations are prioritized by impact and feasibility.

### Key Recommendations Summary

- **High Priority:** {len([r for r in recommendations if r.get('priority') == 'HIGH'])} recommendations
- **Medium Priority:** {len([r for r in recommendations if r.get('priority') == 'MEDIUM'])} recommendations
- **Market Opportunities:** {len(opportunities)} identified
- **Risks Identified:** {len(risks)} risks requiring attention

---

## Performance Trends Analysis

### Improving Trends

"""
        
        for trend in trends.get("improving", []):
            content += f"- ✅ {trend}\n"
        
        content += "\n### Declining Trends\n\n"
        for trend in trends.get("declining", []):
            content += f"- ⚠️  {trend}\n"
        
        content += "\n### Stable Trends\n\n"
        for trend in trends.get("stable", []):
            content += f"- ➡️  {trend}\n"
        
        content += f"""

---

## Market Opportunities

"""
        
        for i, opp in enumerate(opportunities, 1):
            content += f"""
### {i}. {opp.get('category', 'Opportunity')}

**Priority:** {opp.get('priority', 'MEDIUM')}  
**Description:** {opp.get('description', '')}  
**Recommended Action:** {opp.get('action', '')}

"""
        
        content += f"""

---

## Risk Assessment

"""
        
        for i, risk in enumerate(risks, 1):
            content += f"""
### {i}. {risk.get('category', 'Risk')}

**Priority:** {risk.get('priority', 'MEDIUM')}  
**Description:** {risk.get('description', '')}  
**Mitigation Action:** {risk.get('action', '')}

"""
        
        content += f"""

---

## Strategic Recommendations

### High Priority Recommendations

"""
        
        high_priority = [r for r in recommendations if r.get("priority") == "HIGH"]
        for i, rec in enumerate(high_priority, 1):
            content += f"""
#### {i}. {rec.get('category', 'Recommendation')}

**Recommendation:** {rec.get('recommendation', '')}

**Action Items:**
"""
            for action in rec.get("action_items", []):
                content += f"- {action}\n"
        
        content += "\n### Medium Priority Recommendations\n\n"
        
        medium_priority = [r for r in recommendations if r.get("priority") == "MEDIUM"]
        for i, rec in enumerate(medium_priority, 1):
            content += f"""
#### {i}. {rec.get('category', 'Recommendation')}

**Recommendation:** {rec.get('recommendation', '')}

**Action Items:**
"""
            for action in rec.get("action_items", []):
                content += f"- {action}\n"
        
        content += f"""

---

## Implementation Roadmap

### Immediate Actions (0-3 months)

1. Address high-priority risks
2. Implement high-priority recommendations
3. Establish monitoring and tracking systems

### Short-term Actions (3-6 months)

1. Execute medium-priority recommendations
2. Pursue identified market opportunities
3. Optimize model performance

### Long-term Actions (6-12 months)

1. Scale successful initiatives
2. Expand market presence
3. Continuous improvement and innovation

---

## Success Metrics

Track the following metrics to measure the impact of recommendations:

- **Forecast Accuracy:** Target MAPE < 10%
- **Inventory Optimization:** Reduce excess inventory by 15%
- **Market Share:** Increase market presence in target segments
- **Operational Efficiency:** Improve processing time by 20%

---

**Report Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Generated by:** ML Market Intelligence - Strategic Recommendations System
"""
        
        # Save report
        report_path = self.output_dir / f"strategic_recommendations_{timestamp}.md"
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(content)
        
        # Save JSON data
        report_data = {
            "timestamp": datetime.now().isoformat(),
            "trends": trends,
            "opportunities": opportunities,
            "risks": risks,
            "recommendations": recommendations
        }
        
        json_path = self.output_dir / f"strategic_recommendations_{timestamp}.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Strategic recommendations report saved to: {report_path}")
        
        return {
            "report_path": str(report_path),
            "json_path": str(json_path)
        }
    
    def run_analysis(self):
        """Execute complete strategic recommendations analysis."""
        print("\n" + "="*80)
        print("💡 STRATEGIC RECOMMENDATIONS SYSTEM")
        print("="*80)
        
        # Load data
        print("📊 Loading data from all phases...")
        data = self.load_all_data()
        
        if not data:
            print("⚠️  No data found. Please run phases 1-4 first.")
            return None
        
        # Analyze trends
        print("📈 Analyzing performance trends...")
        trends = self.analyze_performance_trends(data)
        
        # Identify opportunities
        print("🔍 Identifying opportunities and risks...")
        opportunities, risks = self.identify_opportunities(data)
        
        # Generate recommendations
        print("💡 Generating recommendations...")
        recommendations = []
        recommendations.extend(self.generate_inventory_recommendations(data))
        recommendations.extend(self.generate_technology_recommendations(data))
        recommendations.extend(self.generate_market_recommendations(data))
        
        # Generate report
        print("📝 Generating strategic recommendations report...")
        report_info = self.generate_report(trends, opportunities, risks, recommendations)
        
        print("\n✅ Strategic recommendations analysis complete!")
        return report_info


if __name__ == '__main__':
    recommender = StrategicRecommendations()
    recommender.run_analysis()

