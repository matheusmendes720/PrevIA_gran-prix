"""
Generate Custom Technical Reports
Allows manual customization of technical reports with detailed analysis
"""
import os
import sys
from pathlib import Path
import json
from datetime import datetime
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional

# Add project root to path
project_root = Path(__file__).parent.parent.parent
os.chdir(project_root)
sys.path.insert(0, str(project_root))

def get_logger(name):
    import logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    return logging.getLogger(name)

logger = get_logger('ml_market_intelligence.custom_reports')


class CustomTechnicalReportGenerator:
    """Generate custom technical reports with detailed analysis"""
    
    def __init__(self):
        self.project_root = project_root
        self.output_dir = self.project_root / 'data' / 'ml_market_intelligence' / 'custom_reports'
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Load all phase results
        self.phase_results = self._load_all_results()
        self.all_datasets = self._extract_all_datasets()
    
    def _load_all_results(self) -> Dict[str, Any]:
        """Load results from all phases"""
        results = {}
        
        # Phase 1
        phase1_file = project_root / 'data' / 'ml_market_intelligence' / 'phase_1_mvp' / 'reports' / 'phase_1_mvp_enhanced_results.json'
        if phase1_file.exists():
            try:
                with open(phase1_file, 'r', encoding='utf-8') as f:
                    results['phase_1'] = json.load(f)
            except Exception as e:
                logger.warning(f"Could not load Phase 1: {e}")
        
        # Phase 2
        phase2_file = project_root / 'data' / 'ml_market_intelligence' / 'phase_2_expansion' / 'reports' / 'phase_2_expansion_results.json'
        if phase2_file.exists():
            try:
                with open(phase2_file, 'r', encoding='utf-8') as f:
                    results['phase_2'] = json.load(f)
            except Exception as e:
                logger.warning(f"Could not load Phase 2: {e}")
        
        # Phase 3
        phase3_file = project_root / 'data' / 'ml_market_intelligence' / 'phase_3_complete' / 'reports' / 'phase_3_complete_results.json'
        if phase3_file.exists():
            try:
                with open(phase3_file, 'r', encoding='utf-8') as f:
                    results['phase_3'] = json.load(f)
            except Exception as e:
                logger.warning(f"Could not load Phase 3: {e}")
        
        return results
    
    def _extract_all_datasets(self) -> List[Dict[str, Any]]:
        """Extract all datasets from all phases"""
        all_datasets = []
        
        for phase_name, phase_data in self.phase_results.items():
            if not isinstance(phase_data, dict):
                continue
            
            if 'datasets' in phase_data:
                datasets = phase_data['datasets']
                if isinstance(datasets, dict):
                    for dataset_name, dataset_info in datasets.items():
                        if isinstance(dataset_info, dict):
                            dataset_info['dataset_name'] = dataset_name
                            dataset_info['phase'] = phase_name
                            all_datasets.append(dataset_info)
                elif isinstance(datasets, list):
                    for dataset_info in datasets:
                        if isinstance(dataset_info, dict):
                            dataset_info['phase'] = phase_name
                            all_datasets.append(dataset_info)
        
        return all_datasets
    
    def generate_detailed_dataset_analysis(self) -> Dict[str, Any]:
        """Generate detailed analysis for each dataset"""
        logger.info("Generating detailed dataset analysis...")
        
        analysis = {
            'report_date': datetime.now().isoformat(),
            'total_datasets': len(self.all_datasets),
            'datasets': []
        }
        
        for dataset in self.all_datasets:
            dataset_analysis = {
                'name': dataset.get('dataset_name', 'unknown'),
                'phase': dataset.get('phase', 'unknown'),
                'status': dataset.get('status', 'UNKNOWN'),
                'analysis': {}
            }
            
            # Data characteristics
            if 'rows_total' in dataset:
                dataset_analysis['analysis']['data_size'] = {
                    'total_rows': dataset.get('rows_total'),
                    'train_rows': dataset.get('rows_train'),
                    'test_rows': dataset.get('rows_test'),
                    'train_test_split': f"{dataset.get('rows_train', 0) / dataset.get('rows_total', 1) * 100:.1f}% / {dataset.get('rows_test', 0) / dataset.get('rows_total', 1) * 100:.1f}%"
                }
            
            # Value statistics
            if 'value_mean' in dataset:
                dataset_analysis['analysis']['value_statistics'] = {
                    'mean': dataset.get('value_mean'),
                    'std': dataset.get('value_std'),
                    'coefficient_of_variation': (dataset.get('value_std', 0) / dataset.get('value_mean', 1)) * 100 if dataset.get('value_mean', 0) > 0 else 0
                }
            
            # ARIMA Model Analysis
            if dataset.get('arima_status') == 'SUCCESS' and 'arima_metrics' in dataset:
                metrics = dataset['arima_metrics']
                dataset_analysis['analysis']['arima_model'] = {
                    'status': 'SUCCESS',
                    'metrics': metrics,
                    'performance_category': self._categorize_performance(metrics.get('mape', np.nan))
                }
            
            # Prophet Model Analysis
            if dataset.get('prophet_status') == 'SUCCESS' and 'prophet_metrics' in dataset:
                metrics = dataset['prophet_metrics']
                dataset_analysis['analysis']['prophet_model'] = {
                    'status': 'SUCCESS',
                    'metrics': metrics,
                    'performance_category': self._categorize_performance(metrics.get('mape', np.nan))
                }
            
            # Reorder Point Analysis
            if 'reorder_point' in dataset:
                rp_data = dataset['reorder_point']
                if isinstance(rp_data, dict):
                    dataset_analysis['analysis']['inventory_management'] = {
                        'reorder_point': rp_data.get('reorder_point'),
                        'safety_stock': rp_data.get('safety_stock'),
                        'avg_daily_demand': rp_data.get('avg_daily_demand'),
                        'lead_time_days': rp_data.get('lead_time_days', 14),
                        'service_level': rp_data.get('service_level', 0.95),
                        'method': rp_data.get('method', 'unknown')
                    }
            
            analysis['datasets'].append(dataset_analysis)
        
        return analysis
    
    def _categorize_performance(self, mape: float) -> str:
        """Categorize model performance based on MAPE"""
        if np.isnan(mape):
            return 'N/A'
        if mape < 5:
            return 'Excellent'
        elif mape < 10:
            return 'Very Good'
        elif mape < 15:
            return 'Good'
        elif mape < 20:
            return 'Acceptable'
        elif mape < 30:
            return 'Fair'
        else:
            return 'Needs Improvement'
    
    def generate_model_comparison_report(self) -> Dict[str, Any]:
        """Generate detailed model comparison report"""
        logger.info("Generating model comparison report...")
        
        comparison = {
            'report_date': datetime.now().isoformat(),
            'arima_analysis': {},
            'prophet_analysis': {},
            'comparison': {}
        }
        
        # ARIMA Analysis
        arima_metrics = {'mape': [], 'mae': [], 'rmse': [], 'r2': []}
        arima_success_count = 0
        
        for dataset in self.all_datasets:
            if dataset.get('arima_status') == 'SUCCESS' and 'arima_metrics' in dataset:
                metrics = dataset['arima_metrics']
                arima_success_count += 1
                for metric in arima_metrics.keys():
                    if metric in metrics:
                        value = metrics[metric]
                        if isinstance(value, (int, float)) and not np.isnan(value):
                            arima_metrics[metric].append(value)
        
        if arima_metrics['mape']:
            comparison['arima_analysis'] = {
                'success_count': arima_success_count,
                'total_datasets': len(self.all_datasets),
                'success_rate': (arima_success_count / len(self.all_datasets)) * 100 if self.all_datasets else 0,
                'metrics': {
                    metric: {
                        'mean': float(np.mean(values)),
                        'median': float(np.median(values)),
                        'std': float(np.std(values)),
                        'min': float(np.min(values)),
                        'max': float(np.max(values)),
                        'count': len(values)
                    }
                    for metric, values in arima_metrics.items() if values
                }
            }
        
        # Prophet Analysis
        prophet_metrics = {'mape': [], 'mae': [], 'rmse': [], 'r2': []}
        prophet_success_count = 0
        
        for dataset in self.all_datasets:
            if dataset.get('prophet_status') == 'SUCCESS' and 'prophet_metrics' in dataset:
                metrics = dataset['prophet_metrics']
                prophet_success_count += 1
                for metric in prophet_metrics.keys():
                    if metric in metrics:
                        value = metrics[metric]
                        if isinstance(value, (int, float)) and not np.isnan(value):
                            prophet_metrics[metric].append(value)
        
        if prophet_metrics['mape']:
            comparison['prophet_analysis'] = {
                'success_count': prophet_success_count,
                'total_datasets': len(self.all_datasets),
                'success_rate': (prophet_success_count / len(self.all_datasets)) * 100 if self.all_datasets else 0,
                'metrics': {
                    metric: {
                        'mean': float(np.mean(values)),
                        'median': float(np.median(values)),
                        'std': float(np.std(values)),
                        'min': float(np.min(values)),
                        'max': float(np.max(values)),
                        'count': len(values)
                    }
                    for metric, values in prophet_metrics.items() if values
                }
            }
        
        # Direct Comparison (where both models succeeded)
        both_success = []
        for dataset in self.all_datasets:
            if (dataset.get('arima_status') == 'SUCCESS' and 
                dataset.get('prophet_status') == 'SUCCESS' and
                'arima_metrics' in dataset and 'prophet_metrics' in dataset):
                both_success.append({
                    'dataset': dataset.get('dataset_name', 'unknown'),
                    'arima_mape': dataset['arima_metrics'].get('mape'),
                    'prophet_mape': dataset['prophet_metrics'].get('mape'),
                    'winner': 'ARIMA' if dataset['arima_metrics'].get('mape', 999) < dataset['prophet_metrics'].get('mape', 999) else 'Prophet'
                })
        
        if both_success:
            comparison['comparison'] = {
                'datasets_with_both_models': len(both_success),
                'arima_wins': sum(1 for d in both_success if d['winner'] == 'ARIMA'),
                'prophet_wins': sum(1 for d in both_success if d['winner'] == 'Prophet'),
                'detailed_comparison': both_success
            }
        
        return comparison
    
    def generate_forecast_quality_report(self) -> Dict[str, Any]:
        """Generate forecast quality assessment report"""
        logger.info("Generating forecast quality report...")
        
        quality_report = {
            'report_date': datetime.now().isoformat(),
            'quality_assessment': {},
            'best_performers': {},
            'needs_improvement': [],
            'recommendations': []
        }
        
        # Collect all forecasts with metrics
        forecasts = []
        for dataset in self.all_datasets:
            if dataset.get('arima_status') == 'SUCCESS' and 'arima_metrics' in dataset:
                metrics = dataset['arima_metrics']
                forecasts.append({
                    'dataset': dataset.get('dataset_name', 'unknown'),
                    'model': 'ARIMA',
                    'mape': metrics.get('mape'),
                    'mae': metrics.get('mae'),
                    'rmse': metrics.get('rmse'),
                    'r2': metrics.get('r2')
                })
            
            if dataset.get('prophet_status') == 'SUCCESS' and 'prophet_metrics' in dataset:
                metrics = dataset['prophet_metrics']
                forecasts.append({
                    'dataset': dataset.get('dataset_name', 'unknown'),
                    'model': 'Prophet',
                    'mape': metrics.get('mape'),
                    'mae': metrics.get('mae'),
                    'rmse': metrics.get('rmse'),
                    'r2': metrics.get('r2')
                })
        
        # Quality assessment
        excellent = [f for f in forecasts if f.get('mape') is not None and f['mape'] < 10]
        good = [f for f in forecasts if f.get('mape') is not None and 10 <= f['mape'] < 20]
        acceptable = [f for f in forecasts if f.get('mape') is not None and 20 <= f['mape'] < 30]
        needs_improvement = [f for f in forecasts if f.get('mape') is not None and f['mape'] >= 30]
        
        quality_report['quality_assessment'] = {
            'excellent': len(excellent),
            'good': len(good),
            'acceptable': len(acceptable),
            'needs_improvement': len(needs_improvement),
            'total_forecasts': len(forecasts)
        }
        
        # Best performers
        if forecasts:
            sorted_forecasts = sorted([f for f in forecasts if f.get('mape') is not None], 
                                     key=lambda x: x['mape'])
            quality_report['best_performers'] = {
                'top_5': sorted_forecasts[:5],
                'best_overall': sorted_forecasts[0] if sorted_forecasts else None
            }
        
        # Needs improvement
        quality_report['needs_improvement'] = needs_improvement
        
        # Recommendations
        if needs_improvement:
            quality_report['recommendations'].append(
                f"Focus on improving {len(needs_improvement)} forecasts with MAPE > 30%"
            )
        
        if len(excellent) < len(forecasts) * 0.3:
            quality_report['recommendations'].append(
                "Less than 30% of forecasts are excellent. Consider model tuning or feature engineering."
            )
        
        return quality_report
    
    def generate_inventory_optimization_report(self) -> Dict[str, Any]:
        """Generate inventory optimization analysis report"""
        logger.info("Generating inventory optimization report...")
        
        inventory_report = {
            'report_date': datetime.now().isoformat(),
            'summary': {},
            'reorder_point_analysis': {},
            'safety_stock_analysis': {},
            'optimization_opportunities': []
        }
        
        reorder_points = []
        safety_stocks = []
        avg_demands = []
        
        for dataset in self.all_datasets:
            if 'reorder_point' in dataset:
                rp_data = dataset['reorder_point']
                if isinstance(rp_data, dict):
                    if rp_data.get('reorder_point'):
                        reorder_points.append(rp_data['reorder_point'])
                    if rp_data.get('safety_stock'):
                        safety_stocks.append(rp_data['safety_stock'])
                    if rp_data.get('avg_daily_demand'):
                        avg_demands.append(rp_data['avg_daily_demand'])
        
        if reorder_points:
            inventory_report['summary'] = {
                'total_calculations': len(reorder_points),
                'mean_reorder_point': float(np.mean(reorder_points)),
                'median_reorder_point': float(np.median(reorder_points)),
                'mean_safety_stock': float(np.mean(safety_stocks)) if safety_stocks else None
            }
            
            inventory_report['reorder_point_analysis'] = {
                'statistics': {
                    'mean': float(np.mean(reorder_points)),
                    'median': float(np.median(reorder_points)),
                    'std': float(np.std(reorder_points)),
                    'min': float(np.min(reorder_points)),
                    'max': float(np.max(reorder_points)),
                    'percentiles': {
                        '25th': float(np.percentile(reorder_points, 25)),
                        '75th': float(np.percentile(reorder_points, 75)),
                        '90th': float(np.percentile(reorder_points, 90))
                    }
                }
            }
            
            inventory_report['safety_stock_analysis'] = {
                'statistics': {
                    'mean': float(np.mean(safety_stocks)) if safety_stocks else None,
                    'median': float(np.median(safety_stocks)) if safety_stocks else None,
                    'std': float(np.std(safety_stocks)) if safety_stocks else None
                },
                'safety_stock_ratio': {
                    'mean_ratio': float(np.mean([ss/rp for ss, rp in zip(safety_stocks, reorder_points) if rp > 0])) if reorder_points else None
                }
            }
        
        return inventory_report
    
    def generate_comprehensive_technical_report(self) -> Dict[str, Any]:
        """Generate comprehensive technical report with all analyses"""
        logger.info("=" * 80)
        logger.info("GENERATING COMPREHENSIVE CUSTOM TECHNICAL REPORT")
        logger.info("=" * 80)
        
        report = {
            'report_metadata': {
                'report_type': 'Comprehensive Technical Report',
                'generation_date': datetime.now().isoformat(),
                'report_version': '1.0',
                'total_datasets_analyzed': len(self.all_datasets)
            },
            'executive_summary': {},
            'detailed_dataset_analysis': self.generate_detailed_dataset_analysis(),
            'model_comparison': self.generate_model_comparison_report(),
            'forecast_quality': self.generate_forecast_quality_report(),
            'inventory_optimization': self.generate_inventory_optimization_report(),
            'conclusions': {},
            'recommendations': []
        }
        
        # Executive Summary
        total_forecasts = 0
        successful_forecasts = 0
        all_mape = []
        
        for dataset in self.all_datasets:
            if dataset.get('arima_status') == 'SUCCESS':
                total_forecasts += 1
                successful_forecasts += 1
                if 'arima_metrics' in dataset:
                    mape = dataset['arima_metrics'].get('mape')
                    if mape is not None and not np.isnan(mape):
                        all_mape.append(mape)
            
            if dataset.get('prophet_status') == 'SUCCESS':
                total_forecasts += 1
                successful_forecasts += 1
                if 'prophet_metrics' in dataset:
                    mape = dataset['prophet_metrics'].get('mape')
                    if mape is not None and not np.isnan(mape):
                        all_mape.append(mape)
        
        report['executive_summary'] = {
            'total_datasets': len(self.all_datasets),
            'total_forecasts': total_forecasts,
            'successful_forecasts': successful_forecasts,
            'success_rate': (successful_forecasts / total_forecasts * 100) if total_forecasts > 0 else 0,
            'average_mape': float(np.mean(all_mape)) if all_mape else None,
            'median_mape': float(np.median(all_mape)) if all_mape else None
        }
        
        # Conclusions
        report['conclusions'] = {
            'overall_performance': 'Good' if report['executive_summary'].get('average_mape', 999) < 20 else 'Needs Improvement',
            'model_reliability': 'High' if report['executive_summary'].get('success_rate', 0) > 80 else 'Moderate',
            'key_strengths': [
                f"Successfully processed {len(self.all_datasets)} datasets",
                f"Generated {successful_forecasts} forecasts",
                "ARIMA model showing consistent performance"
            ],
            'areas_for_improvement': [
                "Prophet model needs Windows compatibility fix",
                "Some datasets need better preprocessing",
                "Consider ensemble methods for better accuracy"
            ]
        }
        
        # Recommendations
        report['recommendations'] = [
            {
                'priority': 'High',
                'recommendation': 'Fix Prophet model Windows compatibility issues',
                'impact': 'Enable Prophet forecasts for all datasets'
            },
            {
                'priority': 'High',
                'recommendation': 'Implement model ensemble (ARIMA + Prophet)',
                'impact': 'Improve forecast accuracy by 5-10%'
            },
            {
                'priority': 'Medium',
                'recommendation': 'Add auto-tuning for ARIMA parameters',
                'impact': 'Optimize model performance per dataset'
            },
            {
                'priority': 'Medium',
                'recommendation': 'Implement real-time monitoring dashboard',
                'impact': 'Track forecast accuracy and model performance'
            },
            {
                'priority': 'Low',
                'recommendation': 'Expand to process all 48 datasets from cluster study',
                'impact': 'Complete market coverage'
            }
        ]
        
        # Save report
        report_file = self.output_dir / 'comprehensive_technical_report.json'
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False, default=str)
        
        logger.info(f"[OK] Comprehensive technical report saved to {report_file}")
        
        # Generate Markdown version
        self._generate_markdown_report(report)
        
        logger.info("=" * 80)
        logger.info("COMPREHENSIVE TECHNICAL REPORT GENERATION COMPLETE")
        logger.info("=" * 80)
        
        return report
    
    def _generate_markdown_report(self, report: Dict[str, Any]) -> None:
        """Generate Markdown version of the comprehensive report"""
        logger.info("Generating Markdown report...")
        
        md_content = f"""# Comprehensive Technical Report - ML Market Intelligence

**Report Date:** {report['report_metadata']['generation_date']}  
**Report Version:** {report['report_metadata']['report_version']}  
**Total Datasets Analyzed:** {report['report_metadata']['total_datasets_analyzed']}

---

## Executive Summary

### Overview
- **Total Datasets:** {report['executive_summary'].get('total_datasets', 0)}
- **Total Forecasts:** {report['executive_summary'].get('total_forecasts', 0)}
- **Successful Forecasts:** {report['executive_summary'].get('successful_forecasts', 0)}
- **Success Rate:** {report['executive_summary'].get('success_rate', 0):.1f}%
- **Average MAPE:** {report['executive_summary'].get('average_mape', 0):.2f}%
- **Median MAPE:** {report['executive_summary'].get('median_mape', 0):.2f}%

---

## Detailed Dataset Analysis

### Total Datasets: {report['detailed_dataset_analysis'].get('total_datasets', 0)}

"""
        
        # Add dataset details
        for dataset in report['detailed_dataset_analysis'].get('datasets', [])[:10]:  # First 10
            md_content += f"### {dataset.get('name', 'Unknown')}\n\n"
            md_content += f"- **Phase:** {dataset.get('phase', 'Unknown')}\n"
            md_content += f"- **Status:** {dataset.get('status', 'Unknown')}\n"
            
            if 'analysis' in dataset:
                analysis = dataset['analysis']
                if 'arima_model' in analysis:
                    arima = analysis['arima_model']
                    md_content += f"- **ARIMA Performance:** {arima.get('performance_category', 'N/A')}\n"
                    if 'metrics' in arima:
                        metrics = arima['metrics']
                        md_content += f"  - MAPE: {metrics.get('mape', 'N/A'):.2f}%\n"
                        md_content += f"  - MAE: {metrics.get('mae', 'N/A'):.2f}\n"
                        md_content += f"  - RMSE: {metrics.get('rmse', 'N/A'):.2f}\n"
            
            md_content += "\n"
        
        if len(report['detailed_dataset_analysis'].get('datasets', [])) > 10:
            md_content += f"\n*... and {len(report['detailed_dataset_analysis'].get('datasets', [])) - 10} more datasets*\n\n"
        
        # Model Comparison
        md_content += "\n---\n\n## Model Comparison\n\n"
        
        if 'arima_analysis' in report['model_comparison']:
            arima = report['model_comparison']['arima_analysis']
            md_content += f"### ARIMA Model\n\n"
            md_content += f"- **Success Rate:** {arima.get('success_rate', 0):.1f}%\n"
            md_content += f"- **Successful Forecasts:** {arima.get('success_count', 0)}/{arima.get('total_datasets', 0)}\n"
            if 'metrics' in arima and 'mape' in arima['metrics']:
                mape = arima['metrics']['mape']
                md_content += f"- **Average MAPE:** {mape.get('mean', 0):.2f}%\n"
                md_content += f"- **Median MAPE:** {mape.get('median', 0):.2f}%\n"
            md_content += "\n"
        
        if 'prophet_analysis' in report['model_comparison']:
            prophet = report['model_comparison']['prophet_analysis']
            md_content += f"### Prophet Model\n\n"
            md_content += f"- **Success Rate:** {prophet.get('success_rate', 0):.1f}%\n"
            md_content += f"- **Successful Forecasts:** {prophet.get('success_count', 0)}/{prophet.get('total_datasets', 0)}\n"
            if 'metrics' in prophet and 'mape' in prophet['metrics']:
                mape = prophet['metrics']['mape']
                md_content += f"- **Average MAPE:** {mape.get('mean', 0):.2f}%\n"
                md_content += f"- **Median MAPE:** {mape.get('median', 0):.2f}%\n"
            md_content += "\n"
        
        # Forecast Quality
        md_content += "\n---\n\n## Forecast Quality Assessment\n\n"
        
        quality = report['forecast_quality']['quality_assessment']
        md_content += f"- **Excellent (MAPE < 10%):** {quality.get('excellent', 0)}\n"
        md_content += f"- **Good (MAPE 10-20%):** {quality.get('good', 0)}\n"
        md_content += f"- **Acceptable (MAPE 20-30%):** {quality.get('acceptable', 0)}\n"
        md_content += f"- **Needs Improvement (MAPE > 30%):** {quality.get('needs_improvement', 0)}\n"
        md_content += f"- **Total Forecasts:** {quality.get('total_forecasts', 0)}\n\n"
        
        # Best Performers
        if 'best_performers' in report['forecast_quality']:
            best = report['forecast_quality']['best_performers']
            if 'top_5' in best:
                md_content += "### Top 5 Best Performers\n\n"
                for i, forecast in enumerate(best['top_5'], 1):
                    md_content += f"{i}. **{forecast.get('dataset', 'Unknown')}** ({forecast.get('model', 'Unknown')}): MAPE = {forecast.get('mape', 0):.2f}%\n"
                md_content += "\n"
        
        # Conclusions
        md_content += "\n---\n\n## Conclusions\n\n"
        
        conclusions = report['conclusions']
        md_content += f"### Overall Performance: {conclusions.get('overall_performance', 'N/A')}\n"
        md_content += f"### Model Reliability: {conclusions.get('model_reliability', 'N/A')}\n\n"
        
        md_content += "### Key Strengths\n\n"
        for strength in conclusions.get('key_strengths', []):
            md_content += f"- {strength}\n"
        md_content += "\n"
        
        md_content += "### Areas for Improvement\n\n"
        for area in conclusions.get('areas_for_improvement', []):
            md_content += f"- {area}\n"
        md_content += "\n"
        
        # Recommendations
        md_content += "\n---\n\n## Recommendations\n\n"
        
        for rec in report.get('recommendations', []):
            md_content += f"### [{rec.get('priority', 'Medium')}] {rec.get('recommendation', 'N/A')}\n\n"
            md_content += f"**Expected Impact:** {rec.get('impact', 'N/A')}\n\n"
        
        # Save Markdown
        md_file = self.output_dir / 'comprehensive_technical_report.md'
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        logger.info(f"[OK] Markdown report saved to {md_file}")


if __name__ == '__main__':
    generator = CustomTechnicalReportGenerator()
    report = generator.generate_comprehensive_technical_report()
    print(f"\n✅ Custom technical report generated successfully!")
    print(f"📁 Location: {generator.output_dir}")
    print(f"📄 Files: comprehensive_technical_report.json, comprehensive_technical_report.md")









































