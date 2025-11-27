"""
Extract ML Metrics from LEAD TIME and SLA Data
Extracts and analyzes lead time and service level agreement metrics from ML Market Intelligence results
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


class LeadTimeSLAMetricsExtractor:
    """Extract and analyze ML metrics from Lead Time and SLA data"""
    
    def __init__(self):
        self.project_root = project_root
        self.data_dir = project_root / 'data' / 'ml_market_intelligence'
        self.output_dir = self.data_dir / 'custom_reports' / 'lead_time_sla_metrics'
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Load all result files
        self.load_all_results()
        self.extract_metrics()
    
    def load_all_results(self):
        """Load all JSON result files"""
        self.phase_1_results = self.load_json('phase_1_mvp/reports/phase_1_mvp_results.json')
        self.phase_2_results = self.load_json('phase_2_expansion/reports/phase_2_expansion_results.json')
        self.phase_3_results = self.load_json('phase_3_complete/reports/phase_3_complete_results.json')
        self.phase_4_results = self.load_json('phase_4_reports/phase_4_reports_results.json')
    
    def load_json(self, relative_path: str) -> Optional[Dict]:
        """Load JSON file"""
        file_path = self.data_dir / relative_path
        if not file_path.exists():
            print(f"Warning: {file_path} not found")
            return {}
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading {file_path}: {e}")
            return {}
    
    def extract_metrics(self):
        """Extract lead time and SLA metrics from all phases"""
        self.metrics_data = []
        
        # Extract from phase 1
        if self.phase_1_results and 'datasets' in self.phase_1_results:
            for name, data in self.phase_1_results['datasets'].items():
                self.extract_dataset_metrics(name, data, 'phase_1')
        
        # Extract from phase 2
        if self.phase_2_results and 'datasets' in self.phase_2_results:
            for name, data in self.phase_2_results['datasets'].items():
                self.extract_dataset_metrics(name, data, 'phase_2')
        
        # Extract from phase 3
        if self.phase_3_results and 'datasets' in self.phase_3_results:
            for name, data in self.phase_3_results['datasets'].items():
                self.extract_dataset_metrics(name, data, 'phase_3')
        
        # Extract from phase 4 dashboard data
        if self.phase_4_results and 'dashboard_data' in self.phase_4_results:
            for dataset in self.phase_4_results['dashboard_data'].get('datasets', []):
                self.extract_dashboard_metrics(dataset)
        
        # Extract actual lead time data from processed CSV files
        self.extract_from_processed_files()
    
    def extract_dataset_metrics(self, dataset_name: str, data: Dict, phase: str):
        """Extract metrics from dataset"""
        rp = data.get('reorder_point', {})
        if isinstance(rp, dict):
            lead_time = rp.get('lead_time_days')
            service_level = rp.get('service_level')
            
            if lead_time is not None and service_level is not None:
                # Get forecast metrics if available
                arima_metrics = data.get('arima_metrics', {})
                
                self.metrics_data.append({
                    'dataset': dataset_name,
                    'phase': phase,
                    'lead_time_days': lead_time,
                    'service_level': service_level,
                    'safety_stock': rp.get('safety_stock', 0),
                    'reorder_point': rp.get('reorder_point', 0),
                    'expected_demand_lt': rp.get('expected_demand_lt', 0),
                    'avg_daily_demand': rp.get('avg_daily_demand', 0),
                    'mape': arima_metrics.get('mape'),
                    'mae': arima_metrics.get('mae'),
                    'rmse': arima_metrics.get('rmse'),
                    'r2': arima_metrics.get('r2'),
                })
    
    def extract_dashboard_metrics(self, dataset: Dict):
        """Extract metrics from dashboard data"""
        rp = dataset.get('reorder_point', {})
        if isinstance(rp, dict):
            lead_time = rp.get('lead_time_days')
            service_level = rp.get('service_level')
            
            if lead_time is not None and service_level is not None:
                metrics = dataset.get('metrics', {})
                arima_metrics = metrics.get('arima', {}) if isinstance(metrics, dict) else {}
                
                self.metrics_data.append({
                    'dataset': dataset.get('name', 'unknown'),
                    'phase': dataset.get('phase', 'unknown'),
                    'lead_time_days': lead_time,
                    'service_level': service_level,
                    'safety_stock': rp.get('safety_stock', 0),
                    'reorder_point': rp.get('reorder_point', 0),
                    'expected_demand_lt': rp.get('expected_demand_lt', 0),
                    'avg_daily_demand': rp.get('avg_daily_demand', 0),
                    'mape': arima_metrics.get('mape'),
                    'mae': arima_metrics.get('mae'),
                    'rmse': arima_metrics.get('rmse'),
                    'r2': arima_metrics.get('r2'),
                })
    
    def extract_from_processed_files(self):
        """Extract actual lead time data from processed CSV files"""
        processed_dirs = [
            self.data_dir / 'phase_1_mvp' / 'processed_data',
            self.data_dir / 'phase_2_expansion' / 'processed_data',
            self.data_dir / 'phase_3_complete' / 'processed_data',
        ]
        
        for proc_dir in processed_dirs:
            if not proc_dir.exists():
                continue
            
            for csv_file in proc_dir.glob('*_processed.csv'):
                try:
                    df = pd.read_csv(csv_file, nrows=1000)  # Sample first 1000 rows
                    
                    if 'lead_time' in df.columns:
                        lead_times = df['lead_time'].dropna()
                        
                        if len(lead_times) > 0:
                            dataset_name = csv_file.stem.replace('_processed', '')
                            
                            # Calculate lead time statistics from actual data
                            self.metrics_data.append({
                                'dataset': f"{dataset_name}_actual",
                                'phase': proc_dir.parent.name,
                                'lead_time_days': float(lead_times.mean()),
                                'lead_time_std': float(lead_times.std()) if len(lead_times) > 1 else 0.0,
                                'lead_time_min': float(lead_times.min()),
                                'lead_time_max': float(lead_times.max()),
                                'lead_time_median': float(lead_times.median()),
                                'lead_time_p95': float(lead_times.quantile(0.95)) if len(lead_times) > 0 else 0.0,
                                'lead_time_count': int(len(lead_times)),
                                'service_level': 0.95,  # Default
                                'data_source': 'processed_csv',
                            })
                except Exception as e:
                    print(f"Warning: Could not process {csv_file}: {e}")
                    continue
    
    def calculate_ml_metrics(self) -> Dict[str, Any]:
        """Calculate ML metrics from lead time and SLA data"""
        if not self.metrics_data:
            return {}
        
        df = pd.DataFrame(self.metrics_data)
        
        # Lead Time Metrics - use actual data if available, otherwise use calculated
        if 'lead_time_days' in df.columns:
            lead_times = df['lead_time_days'].dropna()
        else:
            lead_times = pd.Series(dtype=float)
        
        # Also extract from actual lead time data if available
        if 'lead_time_std' in df.columns:
            actual_lt_data = df[df['data_source'] == 'processed_csv'] if 'data_source' in df.columns else pd.DataFrame()
            if len(actual_lt_data) > 0:
                # Use actual lead time data for more accurate statistics
                lead_times = actual_lt_data['lead_time_days'].dropna()
        
        service_levels = df['service_level'].dropna() if 'service_level' in df.columns else pd.Series(dtype=float)
        
        # Basic Statistics
        lead_time_stats = {
            'mean': float(lead_times.mean()) if len(lead_times) > 0 else 0,
            'median': float(lead_times.median()) if len(lead_times) > 0 else 0,
            'std': float(lead_times.std()) if len(lead_times) > 0 else 0,
            'min': float(lead_times.min()) if len(lead_times) > 0 else 0,
            'max': float(lead_times.max()) if len(lead_times) > 0 else 0,
            'p25': float(lead_times.quantile(0.25)) if len(lead_times) > 0 else 0,
            'p75': float(lead_times.quantile(0.75)) if len(lead_times) > 0 else 0,
            'p95': float(lead_times.quantile(0.95)) if len(lead_times) > 0 else 0,
        }
        
        service_level_stats = {
            'mean': float(service_levels.mean()) if len(service_levels) > 0 else 0,
            'median': float(service_levels.median()) if len(service_levels) > 0 else 0,
            'std': float(service_levels.std()) if len(service_levels) > 0 else 0,
            'min': float(service_levels.min()) if len(service_levels) > 0 else 0,
            'max': float(service_levels.max()) if len(service_levels) > 0 else 0,
        }
        
        # SLA Compliance Metrics
        target_sla = 0.95  # 95% target
        sla_compliance = {
            'target_sla': target_sla,
            'datasets_meeting_sla': int((service_levels >= target_sla).sum()),
            'total_datasets': len(service_levels),
            'compliance_rate': float((service_levels >= target_sla).mean() * 100) if len(service_levels) > 0 else 0,
            'average_sla': float(service_levels.mean() * 100) if len(service_levels) > 0 else 0,
        }
        
        # Lead Time Variability Metrics
        lead_time_cv = lead_time_stats['std'] / lead_time_stats['mean'] if lead_time_stats['mean'] > 0 else 0
        lead_time_variability = {
            'coefficient_of_variation': float(lead_time_cv),
            'variability_category': 'High' if lead_time_cv > 0.3 else 'Medium' if lead_time_cv > 0.15 else 'Low',
            'range_days': lead_time_stats['max'] - lead_time_stats['min'],
            'iqr_days': lead_time_stats['p75'] - lead_time_stats['p25'],
        }
        
        # Correlation Analysis
        correlations = {}
        if 'mape' in df.columns:
            mape_lt_corr = df[['lead_time_days', 'mape']].corr().iloc[0, 1] if len(df) > 1 else 0
            correlations['lead_time_vs_mape'] = float(mape_lt_corr) if not pd.isna(mape_lt_corr) else 0
        
        if 'safety_stock' in df.columns:
            ss_lt_corr = df[['lead_time_days', 'safety_stock']].corr().iloc[0, 1] if len(df) > 1 else 0
            correlations['lead_time_vs_safety_stock'] = float(ss_lt_corr) if not pd.isna(ss_lt_corr) else 0
        
        if 'service_level' in df.columns and 'safety_stock' in df.columns:
            sla_ss_corr = df[['service_level', 'safety_stock']].corr().iloc[0, 1] if len(df) > 1 else 0
            correlations['service_level_vs_safety_stock'] = float(sla_ss_corr) if not pd.isna(sla_ss_corr) else 0
        
        # Impact Metrics
        impact_metrics = {
            'avg_safety_stock_by_lead_time': {},
            'avg_reorder_point_by_lead_time': {},
        }
        
        # Group by lead time ranges
        if len(df) > 0:
            df['lead_time_range'] = pd.cut(
                df['lead_time_days'],
                bins=[0, 7, 14, 21, 30, float('inf')],
                labels=['0-7 days', '8-14 days', '15-21 days', '22-30 days', '30+ days']
            )
            
            for lt_range in df['lead_time_range'].cat.categories:
                subset = df[df['lead_time_range'] == lt_range]
                if len(subset) > 0:
                    impact_metrics['avg_safety_stock_by_lead_time'][str(lt_range)] = {
                        'mean': float(subset['safety_stock'].mean()),
                        'count': int(len(subset))
                    }
                    impact_metrics['avg_reorder_point_by_lead_time'][str(lt_range)] = {
                        'mean': float(subset['reorder_point'].mean()),
                        'count': int(len(subset))
                    }
        
        # Performance by SLA
        performance_by_sla = {}
        if len(service_levels) > 0:
            df['sla_category'] = pd.cut(
                service_levels,
                bins=[0, 0.90, 0.95, 0.98, 1.0],
                labels=['<90%', '90-95%', '95-98%', '98-100%']
            )
            
            for sla_cat in df['sla_category'].cat.categories:
                subset = df[df['sla_category'] == sla_cat]
                if len(subset) > 0 and 'mape' in subset.columns:
                    mape_values = subset['mape'].dropna()
                    if len(mape_values) > 0:
                        performance_by_sla[str(sla_cat)] = {
                            'avg_mape': float(mape_values.mean()),
                            'count': int(len(subset))
                        }
        
        return {
            'lead_time_statistics': lead_time_stats,
            'service_level_statistics': service_level_stats,
            'sla_compliance': sla_compliance,
            'lead_time_variability': lead_time_variability,
            'correlations': correlations,
            'impact_metrics': impact_metrics,
            'performance_by_sla': performance_by_sla,
            'total_datasets': len(df),
            'extraction_timestamp': datetime.now().isoformat()
        }
    
    def generate_report(self) -> str:
        """Generate markdown report with ML metrics"""
        metrics = self.calculate_ml_metrics()
        
        if not metrics:
            return "# Lead Time and SLA ML Metrics\n\nNo data available."
        
        report = f"""# Lead Time and SLA - ML Metrics Report

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Project:** Nova Corrente - Grand Prix SENAI  
**Total Datasets Analyzed:** {metrics.get('total_datasets', 0)}

---

## Executive Summary

This report extracts and analyzes ML metrics from Lead Time and Service Level Agreement (SLA) data across all ML Market Intelligence pipeline phases.

---

## Lead Time Statistics

### Basic Statistics

- **Mean Lead Time:** {metrics['lead_time_statistics']['mean']:.2f} days
- **Median Lead Time:** {metrics['lead_time_statistics']['median']:.2f} days
- **Standard Deviation:** {metrics['lead_time_statistics']['std']:.2f} days
- **Minimum:** {metrics['lead_time_statistics']['min']:.0f} days
- **Maximum:** {metrics['lead_time_statistics']['max']:.0f} days

### Percentiles

- **25th Percentile (P25):** {metrics['lead_time_statistics']['p25']:.2f} days
- **75th Percentile (P75):** {metrics['lead_time_statistics']['p75']:.2f} days
- **95th Percentile (P95):** {metrics['lead_time_statistics']['p95']:.2f} days

### Variability Analysis

- **Coefficient of Variation:** {metrics['lead_time_variability']['coefficient_of_variation']:.3f}
- **Variability Category:** {metrics['lead_time_variability']['variability_category']}
- **Range:** {metrics['lead_time_variability']['range_days']:.2f} days
- **Interquartile Range (IQR):** {metrics['lead_time_variability']['iqr_days']:.2f} days

---

## Service Level Agreement (SLA) Statistics

### Basic Statistics

- **Mean Service Level:** {metrics['service_level_statistics']['mean']*100:.2f}%
- **Median Service Level:** {metrics['service_level_statistics']['median']*100:.2f}%
- **Standard Deviation:** {metrics['service_level_statistics']['std']*100:.2f}%
- **Minimum:** {metrics['service_level_statistics']['min']*100:.2f}%
- **Maximum:** {metrics['service_level_statistics']['max']*100:.2f}%

### SLA Compliance

- **Target SLA:** {metrics['sla_compliance']['target_sla']*100:.0f}%
- **Datasets Meeting SLA:** {metrics['sla_compliance']['datasets_meeting_sla']}/{metrics['sla_compliance']['total_datasets']}
- **Compliance Rate:** {metrics['sla_compliance']['compliance_rate']:.2f}%
- **Average SLA:** {metrics['sla_compliance']['average_sla']:.2f}%

---

## Correlation Analysis

### Lead Time vs Forecast Accuracy (MAPE)

- **Correlation:** {metrics['correlations'].get('lead_time_vs_mape', 0):.4f}
- **Interpretation:** {'Positive correlation' if metrics['correlations'].get('lead_time_vs_mape', 0) > 0 else 'Negative correlation' if metrics['correlations'].get('lead_time_vs_mape', 0) < 0 else 'No correlation'} between lead time and forecast accuracy

### Lead Time vs Safety Stock

- **Correlation:** {metrics['correlations'].get('lead_time_vs_safety_stock', 0):.4f}
- **Interpretation:** {'Positive correlation' if metrics['correlations'].get('lead_time_vs_safety_stock', 0) > 0 else 'Negative correlation' if metrics['correlations'].get('lead_time_vs_safety_stock', 0) < 0 else 'No correlation'} - Longer lead times {'require' if metrics['correlations'].get('lead_time_vs_safety_stock', 0) > 0 else 'may reduce'} higher safety stock

### Service Level vs Safety Stock

- **Correlation:** {metrics['correlations'].get('service_level_vs_safety_stock', 0):.4f}
- **Interpretation:** {'Positive correlation' if metrics['correlations'].get('service_level_vs_safety_stock', 0) > 0 else 'Negative correlation' if metrics['correlations'].get('service_level_vs_safety_stock', 0) < 0 else 'No correlation'} - Higher service levels {'require' if metrics['correlations'].get('service_level_vs_safety_stock', 0) > 0 else 'may reduce'} higher safety stock

---

## Impact Analysis

### Safety Stock by Lead Time Range

{self._format_impact_table(metrics['impact_metrics']['avg_safety_stock_by_lead_time'], 'Safety Stock')}

### Reorder Point by Lead Time Range

{self._format_impact_table(metrics['impact_metrics']['avg_reorder_point_by_lead_time'], 'Reorder Point')}

---

## Performance by SLA Category

{self._format_performance_table(metrics.get('performance_by_sla', {}))}

---

## Key Insights

{self._generate_insights(metrics)}

---

## Recommendations

{self._generate_recommendations(metrics)}

---

## Dataset-Level Metrics

{self._generate_dataset_table()}

---

**Report Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Generated by:** Lead Time and SLA ML Metrics Extractor
"""
        return report
    
    def _format_impact_table(self, data: Dict, metric_name: str) -> str:
        """Format impact table"""
        if not data:
            return f"No {metric_name} data available by lead time range."
        
        table = f"| Lead Time Range | Average {metric_name} | Dataset Count |\n"
        table += "|----------------|---------------------|---------------|\n"
        
        for lt_range, stats in data.items():
            table += f"| {lt_range} | {stats['mean']:.2f} | {stats['count']} |\n"
        
        return table
    
    def _format_performance_table(self, data: Dict) -> str:
        """Format performance by SLA table"""
        if not data:
            return "No performance data available by SLA category."
        
        table = "| SLA Category | Average MAPE (%) | Dataset Count |\n"
        table += "|--------------|------------------|---------------|\n"
        
        for sla_cat, stats in data.items():
            table += f"| {sla_cat} | {stats['avg_mape']:.2f} | {stats['count']} |\n"
        
        return table
    
    def _generate_dataset_table(self) -> str:
        """Generate dataset-level metrics table"""
        if not self.metrics_data:
            return "No dataset data available."
        
        df = pd.DataFrame(self.metrics_data)
        
        table = "| Dataset | Phase | Lead Time (days) | Service Level (%) | Safety Stock | MAPE (%) |\n"
        table += "|---------|-------|------------------|-------------------|--------------|----------|\n"
        
        for _, row in df.iterrows():
            dataset = row.get('dataset', 'N/A')
            phase = row.get('phase', 'N/A')
            lt = row.get('lead_time_days', 0)
            sla = row.get('service_level', 0) * 100 if row.get('service_level') else 0
            ss = row.get('safety_stock', 0)
            mape = row.get('mape', 0) if row.get('mape') is not None else 0
            
            table += f"| {dataset} | {phase} | {lt:.0f} | {sla:.2f} | {ss:.2f} | {mape:.2f} |\n"
        
        return table
    
    def _generate_insights(self, metrics: Dict) -> str:
        """Generate key insights"""
        insights = []
        
        # Lead time insights
        lt_mean = metrics['lead_time_statistics']['mean']
        if lt_mean > 20:
            insights.append(f"- **Long Lead Times:** Average lead time of {lt_mean:.1f} days indicates potential supply chain challenges")
        elif lt_mean < 10:
            insights.append(f"- **Short Lead Times:** Average lead time of {lt_mean:.1f} days suggests efficient supply chain")
        else:
            insights.append(f"- **Moderate Lead Times:** Average lead time of {lt_mean:.1f} days is within typical range")
        
        # Variability insights
        cv = metrics['lead_time_variability']['coefficient_of_variation']
        if cv > 0.3:
            insights.append(f"- **High Variability:** Coefficient of variation of {cv:.3f} indicates significant lead time uncertainty requiring higher safety stock")
        elif cv < 0.15:
            insights.append(f"- **Low Variability:** Coefficient of variation of {cv:.3f} indicates stable lead times, enabling better inventory optimization")
        else:
            insights.append(f"- **Moderate Variability:** Coefficient of variation of {cv:.3f} indicates manageable lead time variability")
        
        # SLA compliance insights
        compliance = metrics['sla_compliance']['compliance_rate']
        if compliance >= 90:
            insights.append(f"- **Strong SLA Compliance:** {compliance:.1f}% of datasets meet the 95% SLA target, indicating good service level management")
        elif compliance < 70:
            insights.append(f"- **SLA Compliance Concerns:** Only {compliance:.1f}% of datasets meet the 95% SLA target, requiring attention")
        else:
            insights.append(f"- **Moderate SLA Compliance:** {compliance:.1f}% of datasets meet the 95% SLA target, with room for improvement")
        
        # Correlation insights
        lt_mape_corr = metrics['correlations'].get('lead_time_vs_mape', 0)
        if abs(lt_mape_corr) > 0.3:
            direction = 'increases' if lt_mape_corr > 0 else 'decreases'
            insights.append(f"- **Lead Time Impact on Accuracy:** {'Positive' if lt_mape_corr > 0 else 'Negative'} correlation ({lt_mape_corr:.3f}) suggests that longer lead times {direction} forecast accuracy")
        
        lt_ss_corr = metrics['correlations'].get('lead_time_vs_safety_stock', 0)
        if abs(lt_ss_corr) > 0.5:
            insights.append(f"- **Lead Time-Safety Stock Relationship:** Strong correlation ({lt_ss_corr:.3f}) confirms that longer lead times require proportionally higher safety stock")
        
        if not insights:
            insights.append("- Analysis of lead time and SLA metrics reveals standard patterns")
        
        return "\n".join(insights)
    
    def _generate_recommendations(self, metrics: Dict) -> str:
        """Generate recommendations"""
        recommendations = []
        
        # Lead time recommendations
        lt_std = metrics['lead_time_statistics']['std']
        if lt_std > 5:
            recommendations.append("**Reduce Lead Time Variability:** High standard deviation suggests need for supplier relationship management and lead time stabilization initiatives")
        
        # SLA recommendations
        compliance = metrics['sla_compliance']['compliance_rate']
        if compliance < 90:
            recommendations.append("**Improve SLA Compliance:** Focus on datasets below 95% service level target through safety stock optimization and demand forecasting improvements")
        
        # Safety stock recommendations
        lt_ss_corr = metrics['correlations'].get('lead_time_vs_safety_stock', 0)
        if lt_ss_corr > 0.5:
            recommendations.append("**Optimize Safety Stock:** Strong correlation with lead time suggests safety stock optimization opportunities through lead time reduction or better forecasting")
        
        # Variability recommendations
        cv = metrics['lead_time_variability']['coefficient_of_variation']
        if cv > 0.3:
            recommendations.append("**Address Lead Time Variability:** High variability requires buffer stock strategies and supplier performance monitoring")
        
        # General recommendations
        if not recommendations:
            recommendations.append("Continue monitoring lead time and SLA metrics for trends")
            recommendations.append("Consider lead time reduction initiatives for cost savings")
            recommendations.append("Optimize safety stock levels based on lead time and service level targets")
        
        return "\n".join([f"{i+1}. {rec}" for i, rec in enumerate(recommendations)])
    
    def save_results(self):
        """Save extracted metrics and report"""
        metrics = self.calculate_ml_metrics()
        
        # Save JSON
        json_path = self.output_dir / 'lead_time_sla_metrics.json'
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(metrics, f, indent=2, default=str)
        print(f"[OK] Saved metrics JSON: {json_path}")
        
        # Save CSV
        if self.metrics_data:
            df = pd.DataFrame(self.metrics_data)
            csv_path = self.output_dir / 'lead_time_sla_data.csv'
            df.to_csv(csv_path, index=False)
            print(f"[OK] Saved data CSV: {csv_path}")
        
        # Save report
        report = self.generate_report()
        report_path = self.output_dir / 'lead_time_sla_metrics_report.md'
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"[OK] Saved report: {report_path}")
        
        print(f"\n[SUCCESS] All files saved to: {self.output_dir}")


if __name__ == '__main__':
    print("=" * 80)
    print("EXTRACTING LEAD TIME AND SLA ML METRICS")
    print("=" * 80)
    extractor = LeadTimeSLAMetricsExtractor()
    extractor.save_results()
    print("\n[SUCCESS] Lead Time and SLA ML metrics extraction complete!")

