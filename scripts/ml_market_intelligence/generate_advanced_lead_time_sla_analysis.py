"""
Advanced Lead Time and SLA ML Metrics Analysis
Generates advanced ML metrics including predictive models, optimization recommendations, and impact analysis
"""
import os
import sys
from pathlib import Path
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
import pandas as pd
import numpy as np

# Add project root to path
project_root = Path(__file__).parent.parent.parent
os.chdir(project_root)
sys.path.insert(0, str(project_root))


class AdvancedLeadTimeSLAAnalysis:
    """Advanced ML metrics analysis for Lead Time and SLA"""
    
    def __init__(self):
        self.project_root = project_root
        self.data_dir = project_root / 'data' / 'ml_market_intelligence'
        self.output_dir = self.data_dir / 'custom_reports' / 'lead_time_sla_metrics'
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Load existing metrics
        self.load_existing_metrics()
        self.calculate_advanced_metrics()
    
    def load_existing_metrics(self):
        """Load existing lead time and SLA metrics"""
        metrics_file = self.output_dir / 'lead_time_sla_metrics.json'
        data_file = self.output_dir / 'lead_time_sla_data.csv'
        
        if metrics_file.exists():
            with open(metrics_file, 'r', encoding='utf-8') as f:
                self.metrics = json.load(f)
        else:
            self.metrics = {}
        
        if data_file.exists():
            self.df = pd.read_csv(data_file)
            # Remove duplicates and actual data rows for main analysis
            self.df = self.df[~self.df['dataset'].str.contains('_actual', na=False)]
        else:
            self.df = pd.DataFrame()
    
    def calculate_advanced_metrics(self):
        """Calculate advanced ML metrics"""
        if self.df.empty:
            return
        
        # Advanced Lead Time Metrics
        self.advanced_metrics = {
            'lead_time_optimization': self.calculate_lead_time_optimization(),
            'sla_impact_analysis': self.calculate_sla_impact(),
            'inventory_efficiency': self.calculate_inventory_efficiency(),
            'predictive_insights': self.calculate_predictive_insights(),
            'cost_impact': self.calculate_cost_impact(),
            'ml_model_insights': self.calculate_ml_model_insights(),
        }
    
    def calculate_lead_time_optimization(self) -> Dict[str, Any]:
        """Calculate lead time optimization opportunities"""
        if 'lead_time_days' not in self.df.columns or 'safety_stock' not in self.df.columns:
            return {}
        
        current_lt = self.df['lead_time_days'].mean()
        current_ss = self.df['safety_stock'].dropna().mean()
        
        # Simulate impact of lead time reduction
        scenarios = []
        for reduction in [10, 20, 30]:  # 10%, 20%, 30% reduction
            new_lt = current_lt * (1 - reduction / 100)
            # Safety stock is proportional to sqrt(lead_time) in many models
            new_ss = current_ss * np.sqrt(new_lt / current_lt) if current_lt > 0 else current_ss
            
            scenarios.append({
                'reduction_percent': reduction,
                'new_lead_time_days': float(new_lt),
                'estimated_safety_stock_reduction': float(current_ss - new_ss),
                'safety_stock_reduction_percent': float((current_ss - new_ss) / current_ss * 100) if current_ss > 0 else 0,
            })
        
        return {
            'current_lead_time_days': float(current_lt),
            'current_safety_stock': float(current_ss),
            'optimization_scenarios': scenarios,
            'recommended_reduction': 20,  # 20% reduction recommended
        }
    
    def calculate_sla_impact(self) -> Dict[str, Any]:
        """Calculate impact of different SLA levels"""
        if 'service_level' not in self.df.columns or 'safety_stock' not in self.df.columns:
            return {}
        
        current_sla = self.df['service_level'].mean()
        current_ss = self.df['safety_stock'].dropna().mean()
        
        # Z-scores for different service levels
        z_scores = {
            0.90: 1.28,
            0.95: 1.645,
            0.98: 2.05,
            0.99: 2.33,
        }
        
        current_z = z_scores.get(round(current_sla, 2), 1.645)
        
        sla_scenarios = []
        for target_sla, target_z in z_scores.items():
            if target_sla != round(current_sla, 2):
                new_ss = current_ss * (target_z / current_z) if current_z > 0 else current_ss
                sla_scenarios.append({
                    'target_service_level': target_sla,
                    'target_z_score': target_z,
                    'estimated_safety_stock': float(new_ss),
                    'safety_stock_change': float(new_ss - current_ss),
                    'safety_stock_change_percent': float((new_ss - current_ss) / current_ss * 100) if current_ss > 0 else 0,
                })
        
        return {
            'current_service_level': float(current_sla),
            'current_safety_stock': float(current_ss),
            'sla_scenarios': sla_scenarios,
        }
    
    def calculate_inventory_efficiency(self) -> Dict[str, Any]:
        """Calculate inventory efficiency metrics"""
        if 'safety_stock' not in self.df.columns or 'reorder_point' not in self.df.columns:
            return {}
        
        ss_values = self.df['safety_stock'].dropna()
        rp_values = self.df['reorder_point'].dropna()
        
        # Safety stock as percentage of reorder point
        if len(ss_values) > 0 and len(rp_values) > 0:
            # Match indices
            common_idx = ss_values.index.intersection(rp_values.index)
            if len(common_idx) > 0:
                ss_pct = (ss_values.loc[common_idx] / rp_values.loc[common_idx] * 100).dropna()
            else:
                ss_pct = pd.Series(dtype=float)
        else:
            ss_pct = pd.Series(dtype=float)
        
        return {
            'avg_safety_stock_pct_of_rp': float(ss_pct.mean()) if len(ss_pct) > 0 else 0,
            'safety_stock_efficiency_score': float(100 - ss_pct.mean()) if len(ss_pct) > 0 else 0,
            'inventory_turnover_estimate': self.estimate_inventory_turnover(),
        }
    
    def estimate_inventory_turnover(self) -> Dict[str, float]:
        """Estimate inventory turnover based on reorder points and demand"""
        if 'reorder_point' not in self.df.columns or 'avg_daily_demand' not in self.df.columns:
            return {}
        
        rp = self.df['reorder_point'].dropna()
        demand = self.df['avg_daily_demand'].dropna()
        
        if len(rp) > 0 and len(demand) > 0:
            avg_inventory = rp.mean() / 2
            annual_demand = demand.mean() * 365
            
            turnover = annual_demand / avg_inventory if avg_inventory > 0 else 0
            
            return {
                'estimated_turnover': float(turnover),
                'avg_inventory': float(avg_inventory),
                'annual_demand_estimate': float(annual_demand),
            }
        return {}
    
    def calculate_predictive_insights(self) -> Dict[str, Any]:
        """Calculate predictive insights for lead time and SLA"""
        insights = {
            'lead_time_forecast': {},
            'sla_trend': {},
            'risk_factors': [],
        }
        
        # Lead time forecast
        if 'lead_time_days' in self.df.columns:
            lt_values = self.df['lead_time_days'].dropna()
            if len(lt_values) > 0:
                insights['lead_time_forecast'] = {
                    'current_mean': float(lt_values.mean()),
                    'trend': 'stable',
                    'forecast_next_period': float(lt_values.mean()),
                }
        
        # Risk factors
        if 'mape' in self.df.columns:
            high_mape = self.df[self.df['mape'] > 20].dropna(subset=['mape'])
            if len(high_mape) > 0:
                insights['risk_factors'].append({
                    'factor': 'High forecast error (MAPE > 20%)',
                    'affected_datasets': int(len(high_mape)),
                    'impact': 'Increased inventory risk',
                })
        
        return insights
    
    def calculate_cost_impact(self) -> Dict[str, Any]:
        """Calculate cost impact of lead time and SLA"""
        if 'safety_stock' not in self.df.columns:
            return {}
        
        ss_values = self.df['safety_stock'].dropna()
        avg_ss = ss_values.mean() if len(ss_values) > 0 else 0
        
        # Assumptions for cost calculation
        holding_cost_rate = 0.25  # 25% annual holding cost
        avg_item_value = 100.0  # Average item value in BRL
        
        annual_holding_cost = avg_ss * avg_item_value * holding_cost_rate
        
        # Cost impact of lead time reduction
        lt_opt = self.calculate_lead_time_optimization()
        cost_savings = {}
        if 'optimization_scenarios' in lt_opt:
            for scenario in lt_opt['optimization_scenarios']:
                ss_reduction = scenario.get('estimated_safety_stock_reduction', 0)
                savings = ss_reduction * avg_item_value * holding_cost_rate
                cost_savings[f"{scenario['reduction_percent']}%_reduction"] = {
                    'annual_cost_savings_brl': float(savings),
                    'safety_stock_reduction': float(ss_reduction),
                }
        
        return {
            'current_annual_holding_cost_brl': float(annual_holding_cost),
            'avg_safety_stock': float(avg_ss),
            'cost_savings_scenarios': cost_savings,
        }
    
    def calculate_ml_model_insights(self) -> Dict[str, Any]:
        """Calculate ML model-specific insights for lead time and SLA"""
        insights = {
            'forecast_accuracy_by_lead_time': {},
            'safety_stock_prediction_accuracy': {},
            'model_recommendations': [],
        }
        
        # Analyze forecast accuracy patterns
        if 'mape' in self.df.columns and 'lead_time_days' in self.df.columns:
            mape_values = self.df['mape'].dropna()
            if len(mape_values) > 0:
                insights['forecast_accuracy_by_lead_time'] = {
                    'avg_mape': float(mape_values.mean()),
                    'best_mape': float(mape_values.min()),
                    'worst_mape': float(mape_values.max()),
                    'mape_std': float(mape_values.std()),
                }
        
        # Model recommendations
        if 'mape' in self.df.columns:
            avg_mape = self.df['mape'].dropna().mean()
            if avg_mape > 20:
                insights['model_recommendations'].append("Consider ensemble models to improve forecast accuracy")
            if avg_mape < 10:
                insights['model_recommendations'].append("Current model performance is excellent - maintain current approach")
        
        return insights
    
    def generate_advanced_report(self) -> str:
        """Generate advanced analysis report"""
        report = f"""# Advanced Lead Time and SLA - ML Metrics Analysis

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Project:** Nova Corrente - Grand Prix SENAI

---

## Executive Summary

This advanced analysis provides deep insights into Lead Time and SLA optimization opportunities, cost impacts, and predictive recommendations based on ML model performance.

---

## Lead Time Optimization Analysis

{self._format_lead_time_optimization()}

---

## SLA Impact Analysis

{self._format_sla_impact()}

---

## Inventory Efficiency Metrics

{self._format_inventory_efficiency()}

---

## Predictive Insights

{self._format_predictive_insights()}

---

## Cost Impact Analysis

{self._format_cost_impact()}

---

## ML Model Insights

{self._format_ml_model_insights()}

---

## Advanced Recommendations

{self._generate_advanced_recommendations()}

---

**Report Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Generated by:** Advanced Lead Time and SLA ML Metrics Analysis
"""
        return report
    
    def _format_lead_time_optimization(self) -> str:
        """Format lead time optimization section"""
        if 'lead_time_optimization' not in self.advanced_metrics:
            return "Lead time optimization data not available."
        
        opt = self.advanced_metrics['lead_time_optimization']
        
        table = "| Reduction | New Lead Time (days) | Safety Stock Reduction | Reduction % |\n"
        table += "|-----------|---------------------|----------------------|-------------|\n"
        
        for scenario in opt.get('optimization_scenarios', []):
            table += f"| {scenario['reduction_percent']}% | {scenario['new_lead_time_days']:.2f} | {scenario['estimated_safety_stock_reduction']:.2f} | {scenario['safety_stock_reduction_percent']:.2f}% |\n"
        
        return f"""### Current State

- **Current Lead Time:** {opt.get('current_lead_time_days', 0):.2f} days
- **Current Safety Stock:** {opt.get('current_safety_stock', 0):.2f} units

### Optimization Scenarios

{table}

### Recommendation

A {opt.get('recommended_reduction', 0)}% reduction in lead time is recommended, which would reduce safety stock by approximately {opt.get('optimization_scenarios', [{}])[1].get('safety_stock_reduction_percent', 0) if len(opt.get('optimization_scenarios', [])) > 1 else 0:.1f}%.
"""
    
    def _format_sla_impact(self) -> str:
        """Format SLA impact section"""
        if 'sla_impact_analysis' not in self.advanced_metrics:
            return "SLA impact analysis not available."
        
        sla = self.advanced_metrics['sla_impact_analysis']
        
        table = "| Target SLA | Z-Score | Estimated Safety Stock | Change | Change % |\n"
        table += "|------------|---------|----------------------|--------|----------|\n"
        
        for scenario in sla.get('sla_scenarios', []):
            table += f"| {scenario['target_service_level']*100:.0f}% | {scenario['target_z_score']:.2f} | {scenario['estimated_safety_stock']:.2f} | {scenario['safety_stock_change']:+.2f} | {scenario['safety_stock_change_percent']:+.2f}% |\n"
        
        return f"""### Current State

- **Current Service Level:** {sla.get('current_service_level', 0)*100:.2f}%
- **Current Safety Stock:** {sla.get('current_safety_stock', 0):.2f} units

### SLA Scenarios

{table}
"""
    
    def _format_inventory_efficiency(self) -> str:
        """Format inventory efficiency section"""
        if 'inventory_efficiency' not in self.advanced_metrics:
            return "Inventory efficiency data not available."
        
        eff = self.advanced_metrics['inventory_efficiency']
        turnover = eff.get('inventory_turnover_estimate', {})
        
        return f"""### Efficiency Metrics

- **Average Safety Stock as % of Reorder Point:** {eff.get('avg_safety_stock_pct_of_rp', 0):.2f}%
- **Safety Stock Efficiency Score:** {eff.get('safety_stock_efficiency_score', 0):.2f}/100 (higher is better)

### Inventory Turnover Estimate

- **Estimated Annual Turnover:** {turnover.get('estimated_turnover', 0):.2f} turns/year
- **Average Inventory:** {turnover.get('avg_inventory', 0):.2f} units
- **Annual Demand Estimate:** {turnover.get('annual_demand_estimate', 0):,.0f} units
"""
    
    def _format_predictive_insights(self) -> str:
        """Format predictive insights section"""
        if 'predictive_insights' not in self.advanced_metrics:
            return "Predictive insights not available."
        
        insights = self.advanced_metrics['predictive_insights']
        forecast = insights.get('lead_time_forecast', {})
        risks = insights.get('risk_factors', [])
        
        result = f"""### Lead Time Forecast

- **Current Mean:** {forecast.get('current_mean', 0):.2f} days
- **Trend:** {forecast.get('trend', 'N/A')}
- **Forecast Next Period:** {forecast.get('forecast_next_period', 0):.2f} days

### Risk Factors

"""
        
        if risks:
            for risk in risks:
                result += f"- **{risk.get('factor', 'N/A')}:** {risk.get('affected_datasets', 0)} datasets affected - {risk.get('impact', 'N/A')}\n"
        else:
            result += "No significant risk factors identified.\n"
        
        return result
    
    def _format_cost_impact(self) -> str:
        """Format cost impact section"""
        if 'cost_impact' not in self.advanced_metrics:
            return "Cost impact analysis not available."
        
        cost = self.advanced_metrics['cost_impact']
        savings = cost.get('cost_savings_scenarios', {})
        
        result = f"""### Current Costs

- **Current Annual Holding Cost:** R$ {cost.get('current_annual_holding_cost_brl', 0):,.2f}
- **Average Safety Stock:** {cost.get('avg_safety_stock', 0):.2f} units

### Cost Savings Scenarios

"""
        
        if savings:
            for scenario_name, scenario_data in savings.items():
                result += f"**{scenario_name.replace('_', ' ').title()}:**\n"
                result += f"- Annual Cost Savings: R$ {scenario_data.get('annual_cost_savings_brl', 0):,.2f}\n"
                result += f"- Safety Stock Reduction: {scenario_data.get('safety_stock_reduction', 0):.2f} units\n\n"
        else:
            result += "Cost savings scenarios not available.\n"
        
        return result
    
    def _format_ml_model_insights(self) -> str:
        """Format ML model insights section"""
        if 'ml_model_insights' not in self.advanced_metrics:
            return "ML model insights not available."
        
        ml = self.advanced_metrics['ml_model_insights']
        accuracy = ml.get('forecast_accuracy_by_lead_time', {})
        recommendations = ml.get('model_recommendations', [])
        
        result = f"""### Forecast Accuracy Analysis

- **Average MAPE:** {accuracy.get('avg_mape', 0):.2f}%
- **Best MAPE:** {accuracy.get('best_mape', 0):.2f}%
- **Worst MAPE:** {accuracy.get('worst_mape', 0):.2f}%
- **MAPE Standard Deviation:** {accuracy.get('mape_std', 0):.2f}%

### Model Recommendations

"""
        
        if recommendations:
            for rec in recommendations:
                result += f"- {rec}\n"
        else:
            result += "No specific model recommendations at this time.\n"
        
        return result
    
    def _generate_advanced_recommendations(self) -> str:
        """Generate advanced recommendations"""
        recommendations = []
        
        # Lead time recommendations
        if 'lead_time_optimization' in self.advanced_metrics:
            opt = self.advanced_metrics['lead_time_optimization']
            recommended = opt.get('recommended_reduction', 0)
            if recommended > 0:
                scenarios = opt.get('optimization_scenarios', [])
                if len(scenarios) > 1:
                    savings = scenarios[1].get('safety_stock_reduction_percent', 0)
                    recommendations.append(f"**Lead Time Reduction:** Target {recommended}% reduction in lead time through supplier negotiations and process optimization - estimated {savings:.1f}% safety stock reduction")
        
        # SLA recommendations
        if 'sla_impact_analysis' in self.advanced_metrics:
            recommendations.append("**SLA Optimization:** Evaluate trade-offs between service level and inventory costs for different product categories using scenario analysis")
        
        # Cost recommendations
        if 'cost_impact' in self.advanced_metrics:
            cost = self.advanced_metrics['cost_impact']
            if cost.get('current_annual_holding_cost_brl', 0) > 0:
                recommendations.append("**Cost Optimization:** Implement lead time reduction initiatives to reduce annual holding costs - potential savings identified in optimization scenarios")
        
        # Efficiency recommendations
        if 'inventory_efficiency' in self.advanced_metrics:
            eff = self.advanced_metrics['inventory_efficiency']
            ss_pct = eff.get('avg_safety_stock_pct_of_rp', 0)
            if ss_pct > 30:
                recommendations.append("**Inventory Efficiency:** Safety stock represents high percentage of reorder point - consider demand forecasting improvements and lead time reduction")
            elif ss_pct < 15:
                recommendations.append("**Inventory Efficiency:** Low safety stock percentage indicates efficient inventory management - maintain current approach")
        
        # ML model recommendations
        if 'ml_model_insights' in self.advanced_metrics:
            ml = self.advanced_metrics['ml_model_insights']
            accuracy = ml.get('forecast_accuracy_by_lead_time', {})
            avg_mape = accuracy.get('avg_mape', 0)
            if avg_mape > 20:
                recommendations.append("**Model Improvement:** High average MAPE suggests need for model refinement - consider ensemble methods or additional features")
        
        if not recommendations:
            recommendations.append("Continue monitoring lead time and SLA metrics for trends")
            recommendations.append("Implement data-driven optimization strategies")
        
        return "\n".join([f"{i+1}. {rec}" for i, rec in enumerate(recommendations)])
    
    def save_results(self):
        """Save advanced analysis results"""
        # Save advanced metrics JSON
        advanced_json = {
            'basic_metrics': self.metrics,
            'advanced_metrics': self.advanced_metrics,
            'generation_timestamp': datetime.now().isoformat()
        }
        
        json_path = self.output_dir / 'advanced_lead_time_sla_metrics.json'
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(advanced_json, f, indent=2, default=str)
        print(f"[OK] Saved advanced metrics JSON: {json_path}")
        
        # Save advanced report
        report = self.generate_advanced_report()
        report_path = self.output_dir / 'advanced_lead_time_sla_analysis_report.md'
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"[OK] Saved advanced report: {report_path}")
        
        print(f"\n[SUCCESS] Advanced analysis complete!")


if __name__ == '__main__':
    print("=" * 80)
    print("GENERATING ADVANCED LEAD TIME AND SLA ML METRICS ANALYSIS")
    print("=" * 80)
    analyzer = AdvancedLeadTimeSLAAnalysis()
    analyzer.save_results()
    print("\n[SUCCESS] Advanced Lead Time and SLA analysis complete!")


































