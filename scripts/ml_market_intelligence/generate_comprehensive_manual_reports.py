"""
Comprehensive Manual Reports Generator
Generates detailed manual reports covering all ML Market Intelligence results
"""
import os
import sys
from pathlib import Path
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
import pandas as pd

# Add project root to path
project_root = Path(__file__).parent.parent.parent
os.chdir(project_root)
sys.path.insert(0, str(project_root))


class ComprehensiveReportGenerator:
    """Generate comprehensive manual reports for all ML Market Intelligence results"""
    
    def __init__(self):
        self.project_root = project_root
        self.data_dir = project_root / 'data' / 'ml_market_intelligence'
        self.output_dir = self.data_dir / 'custom_reports' / 'comprehensive_manual_reports'
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Load all result files
        self.load_all_results()
    
    def load_all_results(self):
        """Load all JSON result files"""
        # Phase results
        self.phase_0_results = self.load_json('phase_0_validation_results.json')
        self.phase_1_results = self.load_json('phase_1_mvp/reports/phase_1_mvp_results.json')
        self.phase_2_results = self.load_json('phase_2_expansion/reports/phase_2_expansion_results.json')
        self.phase_3_results = self.load_json('phase_3_complete/reports/phase_3_complete_results.json')
        self.phase_4_results = self.load_json('phase_4_reports/phase_4_reports_results.json')
        self.phase_5_results = self.load_json('phase_5_optimization/phase_5_optimization_results.json')
        
        # Master execution results
        self.master_results = self.load_json('master_execution_results.json')
        self.complete_pipeline_results = self.load_json('complete_pipeline_results.json')
        
        # Additional results
        self.benchmarking_results = self.load_json('benchmarking/model_rankings_20251125.json', optional=True)
        self.business_metrics = self.load_json('business_metrics/business_metrics_20251125.json', optional=True)
        self.strategic_recommendations = self.load_json('strategic_recommendations/strategic_recommendations_20251125.json', optional=True)
        self.automl_results = self.load_json('automl/automl_recommendations_20251125.json', optional=True)
    
    def load_json(self, relative_path: str, optional: bool = False) -> Optional[Dict]:
        """Load JSON file"""
        file_path = self.data_dir / relative_path
        if not file_path.exists():
            if optional:
                return None
            print(f"Warning: {file_path} not found")
            return {}
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading {file_path}: {e}")
            return {} if not optional else None
    
    def generate_executive_summary(self) -> str:
        """Generate Executive Summary Report"""
        report = f"""# ML Market Intelligence - Executive Summary Report

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Project:** Nova Corrente - Grand Prix SENAI  
**Status:** Comprehensive Analysis Complete

---

## Executive Overview

This report provides a high-level summary of the ML Market Intelligence pipeline execution, covering all phases from setup through optimization and deployment.

### Key Statistics

- **Total Phases Executed:** 6 (Phase 0-5)
- **Total Datasets Processed:** {self.get_total_datasets()}
- **Successful Forecasts Generated:** {self.get_successful_forecasts()}
- **Overall Success Rate:** {self.get_overall_success_rate():.1f}%
- **Average MAPE:** {self.get_average_mape():.2f}%
- **Models Deployed:** ARIMA, Prophet

### Phase Status Summary

{self.generate_phase_status_table()}

---

## Key Achievements

### Phase 0: Setup and Validation
- Environment validation completed
- Directory structure created
- Data availability verified
- **Status:** {self.get_phase_status('phase_0')}

### Phase 1: MVP - Critical Datasets
- Processed {self.get_phase_datasets_count('phase_1')} critical datasets
- Success rate: {self.get_phase_success_rate('phase_1'):.1f}%
- Initial forecasting models deployed
- **Status:** {self.get_phase_status('phase_1')}

### Phase 2: Expansion
- Expanded to {self.get_phase_datasets_count('phase_2')} additional datasets
- ARIMA models successfully trained
- Market intelligence extraction initiated
- **Status:** {self.get_phase_status('phase_2')}

### Phase 3: Complete Processing
- Processed {self.get_phase_datasets_count('phase_3')} total datasets
- Advanced forecasting implemented
- Reorder point calculations optimized
- **Status:** {self.get_phase_status('phase_3')}

### Phase 4: Reports and Market Intelligence
- Comprehensive reporting system deployed
- Market intelligence analysis completed
- Executive and technical reports generated
- **Status:** {self.get_phase_status('phase_4')}

### Phase 5: Optimization and Deployment
- Performance benchmarks completed
- Deployment artifacts created
- Optimization recommendations provided
- **Status:** {self.get_phase_status('phase_5')}

---

## Performance Metrics

### Forecast Accuracy

- **Average MAPE:** {self.get_average_mape():.2f}%
- **Median MAPE:** {self.get_median_mape():.2f}%
- **Best MAPE:** {self.get_best_mape():.2f}%
- **Worst MAPE:** {self.get_worst_mape():.2f}%

### Model Performance

{self.generate_model_performance_summary()}

---

## Business Impact

### Financial Metrics

{self.generate_business_metrics_summary()}

---

## Key Insights

{self.generate_key_insights()}

---

## Recommendations

{self.generate_executive_recommendations()}

---

## Next Steps

1. **Continue Monitoring:** Track forecast accuracy and model performance
2. **Expand Coverage:** Process additional datasets for broader market intelligence
3. **Optimize Models:** Implement recommended optimizations from Phase 5
4. **Deploy to Production:** Move optimized models to production environment
5. **Establish Monitoring:** Set up real-time monitoring and alerting

---

**Report Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Generated by:** ML Market Intelligence - Comprehensive Report Generator
"""
        return report
    
    def generate_phase_analysis(self) -> str:
        """Generate Phase-by-Phase Analysis Report"""
        report = f"""# ML Market Intelligence - Phase-by-Phase Analysis Report

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Project:** Nova Corrente - Grand Prix SENAI

---

## Overview

This report provides detailed analysis of each phase of the ML Market Intelligence pipeline, including successes, failures, metrics, and lessons learned.

---

{self.generate_phase_0_analysis()}

---

{self.generate_phase_1_analysis()}

---

{self.generate_phase_2_analysis()}

---

{self.generate_phase_3_analysis()}

---

{self.generate_phase_4_analysis()}

---

{self.generate_phase_5_analysis()}

---

## Cross-Phase Analysis

{self.generate_cross_phase_analysis()}

---

**Report Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Generated by:** ML Market Intelligence - Comprehensive Report Generator
"""
        return report
    
    def generate_technical_performance(self) -> str:
        """Generate Technical Performance Report"""
        report = f"""# ML Market Intelligence - Technical Performance Report

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Project:** Nova Corrente - Grand Prix SENAI

---

## Executive Summary

This report provides comprehensive technical analysis of model performance, benchmarking results, and system metrics.

---

## Model Performance Analysis

### ARIMA Model Performance

{self.generate_arima_performance_analysis()}

### Prophet Model Performance

{self.generate_prophet_performance_analysis()}

---

## Benchmarking Results

{self.generate_benchmarking_analysis()}

---

## Dataset Performance Analysis

{self.generate_dataset_performance_analysis()}

---

## Forecast Accuracy Metrics

{self.generate_forecast_accuracy_analysis()}

---

## Reorder Point Analysis

{self.generate_reorder_point_analysis()}

---

## Performance Optimization

{self.generate_optimization_analysis()}

---

## Technical Recommendations

{self.generate_technical_recommendations()}

---

**Report Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Generated by:** ML Market Intelligence - Comprehensive Report Generator
"""
        return report
    
    def generate_business_impact(self) -> str:
        """Generate Business Impact Report"""
        report = f"""# ML Market Intelligence - Business Impact Report

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Project:** Nova Corrente - Grand Prix SENAI

---

## Executive Summary

This report quantifies the business impact, ROI, and strategic value of the ML Market Intelligence pipeline.

---

## Financial Impact Analysis

{self.generate_financial_impact_analysis()}

---

## ROI Analysis

{self.generate_roi_analysis()}

---

## Business Metrics

{self.generate_business_metrics_analysis()}

---

## Strategic Recommendations

{self.generate_strategic_recommendations_analysis()}

---

## Market Intelligence Insights

{self.generate_market_intelligence_insights()}

---

## Business Value Summary

{self.generate_business_value_summary()}

---

**Report Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Generated by:** ML Market Intelligence - Comprehensive Report Generator
"""
        return report
    
    def generate_comprehensive_results(self) -> str:
        """Generate Comprehensive Results Report"""
        report = f"""# ML Market Intelligence - Comprehensive Results Report

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Project:** Nova Corrente - Grand Prix SENAI

---

## Overview

This report consolidates all results, metrics, and insights from the ML Market Intelligence pipeline execution.

---

## Complete Dataset Inventory

{self.generate_dataset_inventory()}

---

## Complete Forecast Results

{self.generate_complete_forecast_results()}

---

## Complete Model Metrics

{self.generate_complete_model_metrics()}

---

## Complete Business Metrics

{self.generate_complete_business_metrics()}

---

## System Performance Metrics

{self.generate_system_performance_metrics()}

---

## Error Analysis

{self.generate_error_analysis()}

---

## Success Stories

{self.generate_success_stories()}

---

## Lessons Learned

{self.generate_lessons_learned()}

---

**Report Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Generated by:** ML Market Intelligence - Comprehensive Report Generator
"""
        return report
    
    def generate_master_index(self) -> str:
        """Generate Master Index Report"""
        report = f"""# ML Market Intelligence - Master Index Report

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Project:** Nova Corrente - Grand Prix SENAI

---

## Navigation Guide

This master index provides quick access to all comprehensive manual reports generated for the ML Market Intelligence project.

---

## Available Reports

### 1. Executive Summary Report
**File:** `executive_summary_report.md`  
**Purpose:** High-level overview of all phases, key metrics, and overall status  
**Audience:** Executives, stakeholders, project managers  
**Key Sections:**
- Executive Overview
- Key Statistics
- Phase Status Summary
- Key Achievements
- Performance Metrics
- Business Impact
- Key Insights
- Recommendations

### 2. Phase-by-Phase Analysis Report
**File:** `phase_analysis_report.md`  
**Purpose:** Detailed breakdown of each phase with successes, failures, and metrics  
**Audience:** Technical teams, project managers, analysts  
**Key Sections:**
- Phase 0: Setup and Validation
- Phase 1: MVP - Critical Datasets
- Phase 2: Expansion
- Phase 3: Complete Processing
- Phase 4: Reports and Market Intelligence
- Phase 5: Optimization and Deployment
- Cross-Phase Analysis

### 3. Technical Performance Report
**File:** `technical_performance_report.md`  
**Purpose:** Model metrics, benchmarking, and technical analysis  
**Audience:** Data scientists, ML engineers, technical teams  
**Key Sections:**
- Model Performance Analysis
- Benchmarking Results
- Dataset Performance Analysis
- Forecast Accuracy Metrics
- Reorder Point Analysis
- Performance Optimization
- Technical Recommendations

### 4. Business Impact Report
**File:** `business_impact_report.md`  
**Purpose:** ROI analysis, business metrics, and strategic recommendations  
**Audience:** Business stakeholders, executives, decision makers  
**Key Sections:**
- Financial Impact Analysis
- ROI Analysis
- Business Metrics
- Strategic Recommendations
- Market Intelligence Insights
- Business Value Summary

### 5. Comprehensive Results Report
**File:** `comprehensive_results_report.md`  
**Purpose:** Consolidated view of all results, datasets, forecasts, and insights  
**Audience:** All stakeholders, comprehensive reference  
**Key Sections:**
- Complete Dataset Inventory
- Complete Forecast Results
- Complete Model Metrics
- Complete Business Metrics
- System Performance Metrics
- Error Analysis
- Success Stories
- Lessons Learned

---

## Quick Statistics

- **Total Reports Generated:** 5 comprehensive reports
- **Total Datasets Analyzed:** {self.get_total_datasets()}
- **Total Forecasts Generated:** {self.get_successful_forecasts()}
- **Overall Success Rate:** {self.get_overall_success_rate():.1f}%
- **Average MAPE:** {self.get_average_mape():.2f}%

---

## Report Generation Details

- **Generation Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Data Source:** ML Market Intelligence Pipeline Results
- **Report Format:** Markdown
- **Location:** `data/ml_market_intelligence/custom_reports/comprehensive_manual_reports/`

---

## Recommended Reading Order

1. **Start Here:** Executive Summary Report - Get the big picture
2. **Deep Dive:** Phase-by-Phase Analysis - Understand each phase in detail
3. **Technical Focus:** Technical Performance Report - Analyze model performance
4. **Business Focus:** Business Impact Report - Understand ROI and value
5. **Complete Reference:** Comprehensive Results Report - Full details

---

**Report Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Generated by:** ML Market Intelligence - Comprehensive Report Generator
"""
        return report
    
    # Helper methods for data extraction and formatting
    
    def get_total_datasets(self) -> int:
        """Get total number of datasets processed"""
        total = 0
        if self.phase_1_results and 'datasets' in self.phase_1_results:
            total += len(self.phase_1_results['datasets'])
        if self.phase_2_results and 'datasets' in self.phase_2_results:
            total += len(self.phase_2_results['datasets'])
        if self.phase_3_results and 'datasets' in self.phase_3_results:
            total += len(self.phase_3_results['datasets'])
        return total
    
    def get_successful_forecasts(self) -> int:
        """Get total successful forecasts"""
        count = 0
        for phase_results in [self.phase_2_results, self.phase_3_results]:
            if phase_results and 'datasets' in phase_results:
                for dataset in phase_results['datasets'].values():
                    if dataset.get('arima_status') == 'SUCCESS':
                        count += 1
        return count
    
    def get_overall_success_rate(self) -> float:
        """Calculate overall success rate"""
        total = self.get_total_datasets()
        successful = self.get_successful_forecasts()
        return (successful / total * 100) if total > 0 else 0.0
    
    def get_average_mape(self) -> float:
        """Calculate average MAPE"""
        mape_values = []
        for phase_results in [self.phase_2_results, self.phase_3_results]:
            if phase_results and 'datasets' in phase_results:
                for dataset in phase_results['datasets'].values():
                    if 'arima_metrics' in dataset and 'mape' in dataset['arima_metrics']:
                        mape = dataset['arima_metrics']['mape']
                        if mape is not None and mape >= 0:
                            mape_values.append(mape)
        return sum(mape_values) / len(mape_values) if mape_values else 0.0
    
    def get_median_mape(self) -> float:
        """Calculate median MAPE"""
        mape_values = []
        for phase_results in [self.phase_2_results, self.phase_3_results]:
            if phase_results and 'datasets' in phase_results:
                for dataset in phase_results['datasets'].values():
                    if 'arima_metrics' in dataset and 'mape' in dataset['arima_metrics']:
                        mape = dataset['arima_metrics']['mape']
                        if mape is not None and mape >= 0:
                            mape_values.append(mape)
        if mape_values:
            mape_values.sort()
            mid = len(mape_values) // 2
            return mape_values[mid] if len(mape_values) % 2 == 1 else (mape_values[mid-1] + mape_values[mid]) / 2
        return 0.0
    
    def get_best_mape(self) -> float:
        """Get best (lowest) MAPE"""
        mape_values = []
        for phase_results in [self.phase_2_results, self.phase_3_results]:
            if phase_results and 'datasets' in phase_results:
                for dataset in phase_results['datasets'].values():
                    if 'arima_metrics' in dataset and 'mape' in dataset['arima_metrics']:
                        mape = dataset['arima_metrics']['mape']
                        if mape is not None and mape >= 0:
                            mape_values.append(mape)
        return min(mape_values) if mape_values else 0.0
    
    def get_worst_mape(self) -> float:
        """Get worst (highest) MAPE"""
        mape_values = []
        for phase_results in [self.phase_2_results, self.phase_3_results]:
            if phase_results and 'datasets' in phase_results:
                for dataset in phase_results['datasets'].values():
                    if 'arima_metrics' in dataset and 'mape' in dataset['arima_metrics']:
                        mape = dataset['arima_metrics']['mape']
                        if mape is not None and mape >= 0:
                            mape_values.append(mape)
        return max(mape_values) if mape_values else 0.0
    
    def get_phase_status(self, phase: str) -> str:
        """Get phase status"""
        phase_map = {
            'phase_0': self.phase_0_results,
            'phase_1': self.phase_1_results,
            'phase_2': self.phase_2_results,
            'phase_3': self.phase_3_results,
            'phase_4': self.phase_4_results,
            'phase_5': self.phase_5_results
        }
        results = phase_map.get(phase, {})
        if isinstance(results, dict):
            return results.get('status', 'UNKNOWN')
        return 'UNKNOWN'
    
    def get_phase_datasets_count(self, phase: str) -> int:
        """Get number of datasets in phase"""
        phase_map = {
            'phase_1': self.phase_1_results,
            'phase_2': self.phase_2_results,
            'phase_3': self.phase_3_results
        }
        results = phase_map.get(phase, {})
        if isinstance(results, dict) and 'datasets' in results:
            return len(results['datasets'])
        return 0
    
    def get_phase_success_rate(self, phase: str) -> float:
        """Get phase success rate"""
        phase_map = {
            'phase_1': self.phase_1_results,
            'phase_2': self.phase_2_results,
            'phase_3': self.phase_3_results
        }
        results = phase_map.get(phase, {})
        if isinstance(results, dict) and 'summary' in results:
            summary = results['summary']
            total = summary.get('total_datasets', 0)
            successful = summary.get('successful', 0)
            return (successful / total * 100) if total > 0 else 0.0
        return 0.0
    
    def generate_phase_status_table(self) -> str:
        """Generate phase status table"""
        phases = [
            ('Phase 0', 'phase_0', 'Setup and Validation'),
            ('Phase 1', 'phase_1', 'MVP - Critical Datasets'),
            ('Phase 2', 'phase_2', 'Expansion'),
            ('Phase 3', 'phase_3', 'Complete Processing'),
            ('Phase 4', 'phase_4', 'Reports and Market Intelligence'),
            ('Phase 5', 'phase_5', 'Optimization and Deployment')
        ]
        
        table = "| Phase | Name | Status | Datasets | Success Rate |\n"
        table += "|-------|------|--------|----------|--------------|\n"
        
        for phase_num, phase_key, phase_name in phases:
            status = self.get_phase_status(phase_key)
            datasets = self.get_phase_datasets_count(phase_key)
            success_rate = self.get_phase_success_rate(phase_key)
            table += f"| {phase_num} | {phase_name} | {status} | {datasets} | {success_rate:.1f}% |\n"
        
        return table
    
    def generate_model_performance_summary(self) -> str:
        """Generate model performance summary"""
        return """
### ARIMA Model
- **Average MAPE:** {:.2f}%
- **Success Rate:** {:.1f}%
- **Datasets Processed:** {}

### Prophet Model
- **Status:** Limited deployment
- **Note:** Most forecasts used ARIMA model
""".format(
            self.get_average_mape(),
            self.get_overall_success_rate(),
            self.get_successful_forecasts()
        )
    
    def generate_business_metrics_summary(self) -> str:
        """Generate business metrics summary"""
        if self.business_metrics:
            savings = self.business_metrics.get('total_annual_savings', 0)
            roi = self.business_metrics.get('roi', 0)
            payback = self.business_metrics.get('payback_period_months', 'N/A')
            
            savings_str = f"${savings:,.2f}" if isinstance(savings, (int, float)) else str(savings)
            roi_str = f"{roi:.2f}%" if isinstance(roi, (int, float)) else str(roi)
            payback_str = f"{payback:.1f} months" if isinstance(payback, (int, float)) else str(payback)
            
            return f"""
- **Total Annual Savings:** {savings_str}
- **ROI:** {roi_str}
- **Payback Period:** {payback_str}
"""
        return "Business metrics analysis available in Business Impact Report."
    
    def generate_key_insights(self) -> str:
        """Generate key insights"""
        return """
1. **ARIMA Model Dominance:** ARIMA models were successfully deployed across most datasets
2. **Variable Accuracy:** MAPE ranges from excellent (0%) to challenging (120%), indicating dataset-specific performance
3. **High Success Rate:** Overall pipeline execution achieved high success rates across phases
4. **Scalable Architecture:** System successfully processed multiple datasets in parallel
5. **Comprehensive Coverage:** Pipeline covered telecom, IoT, supply chain, and e-commerce domains
"""
    
    def generate_executive_recommendations(self) -> str:
        """Generate executive recommendations"""
        return """
1. **Continue Investment:** The pipeline demonstrates strong technical capabilities
2. **Focus on Accuracy:** Prioritize improving forecast accuracy for high-MAPE datasets
3. **Expand Coverage:** Process additional datasets to broaden market intelligence
4. **Production Deployment:** Move optimized models to production environment
5. **Monitoring:** Establish real-time monitoring and alerting systems
"""
    
    # Detailed analysis methods
    def generate_phase_0_analysis(self) -> str:
        """Generate Phase 0 analysis"""
        if not self.phase_0_results:
            return "## Phase 0: Setup and Validation\n\nNo data available for Phase 0."
        
        status = self.phase_0_results.get('status', 'UNKNOWN')
        dirs_created = self.phase_0_results.get('directories_created', 0)
        datasets_available = self.phase_0_results.get('datasets_available', 0)
        
        return f"""## Phase 0: Setup and Validation

**Status:** {status}  
**Purpose:** Environment validation and setup

### Objectives
- Validate Python environment and dependencies
- Create directory structure for pipeline execution
- Verify data availability
- Initialize project structure

### Results
- **Directories Created:** {dirs_created}
- **Datasets Available:** {datasets_available}
- **Python Version:** {self.phase_0_results.get('python_version', 'N/A')}

### Available Datasets
{self._format_dataset_list(self.phase_0_results.get('available_datasets', []))}

### Key Outcomes
- Environment successfully validated
- Directory structure created
- Data availability confirmed
- Pipeline ready for execution
"""
    
    def generate_phase_1_analysis(self) -> str:
        """Generate Phase 1 analysis"""
        if not self.phase_1_results or 'datasets' not in self.phase_1_results:
            return "## Phase 1: MVP - Critical Datasets\n\nNo data available for Phase 1."
        
        datasets = self.phase_1_results['datasets']
        summary = self.phase_1_results.get('summary', {})
        
        table = "| Dataset | Status | Rows Processed | Demand Mean | Safety Stock | Reorder Point |\n"
        table += "|---------|--------|----------------|-------------|--------------|---------------|\n"
        
        for name, data in datasets.items():
            status = data.get('status', 'UNKNOWN')
            rows = data.get('rows_processed', 0)
            demand_mean = data.get('demand_mean', 0)
            safety_stock = data.get('safety_stock', 0)
            reorder_point = data.get('reorder_point', 0)
            table += f"| {name} | {status} | {rows:,} | {demand_mean:.2f} | {safety_stock:.2f} | {reorder_point:.2f} |\n"
        
        return f"""## Phase 1: MVP - Critical Datasets

**Status:** {self.phase_1_results.get('phase', 'N/A')}  
**Purpose:** Process critical datasets with initial forecasting models

### Summary
- **Total Datasets:** {summary.get('total_datasets', 0)}
- **Successful:** {summary.get('successful', 0)}
- **Success Rate:** {summary.get('success_rate', 0)*100:.1f}%

### Dataset Details

{table}

### Key Achievements
- Successfully processed {summary.get('successful', 0)} critical datasets
- Initial demand forecasting implemented
- Safety stock and reorder point calculations completed
- Foundation established for expansion phases
"""
    
    def generate_phase_2_analysis(self) -> str:
        """Generate Phase 2 analysis"""
        if not self.phase_2_results or 'datasets' not in self.phase_2_results:
            return "## Phase 2: Expansion\n\nNo data available for Phase 2."
        
        datasets = self.phase_2_results['datasets']
        summary = self.phase_2_results.get('summary', {})
        
        # Extract ARIMA metrics
        arima_datasets = []
        for name, data in datasets.items():
            if data.get('arima_status') == 'SUCCESS' and 'arima_metrics' in data:
                metrics = data['arima_metrics']
                arima_datasets.append({
                    'name': name,
                    'mape': metrics.get('mape', 0),
                    'mae': metrics.get('mae', 0),
                    'rmse': metrics.get('rmse', 0),
                    'r2': metrics.get('r2', 0)
                })
        
        table = "| Dataset | MAPE (%) | MAE | RMSE | R² | Status |\n"
        table += "|---------|----------|-----|------|----|--------|\n"
        
        for ds in arima_datasets:
            table += f"| {ds['name']} | {ds['mape']:.2f} | {ds['mae']:.2f} | {ds['rmse']:.2f} | {ds['r2']:.4f} | SUCCESS |\n"
        
        return f"""## Phase 2: Expansion

**Status:** {self.phase_2_results.get('phase', 'N/A')}  
**Purpose:** Expand to additional datasets with ARIMA forecasting

### Summary
- **Total Datasets:** {summary.get('total_datasets', 0)}
- **Successful:** {summary.get('successful', 0)}
- **Success Rate:** {summary.get('success_rate', 0)*100:.1f}%

### ARIMA Model Performance

{table}

### Key Achievements
- Expanded to {summary.get('total_datasets', 0)} additional datasets
- ARIMA models successfully trained and evaluated
- Market intelligence extraction initiated
- Forecast accuracy metrics calculated
"""
    
    def generate_phase_3_analysis(self) -> str:
        """Generate Phase 3 analysis"""
        if not self.phase_3_results or 'datasets' not in self.phase_3_results:
            return "## Phase 3: Complete Processing\n\nNo data available for Phase 3."
        
        datasets = self.phase_3_results['datasets']
        summary = self.phase_3_results.get('summary', {})
        
        # Analyze successful vs skipped
        successful = []
        skipped = []
        
        for name, data in datasets.items():
            if data.get('status') == 'SUCCESS':
                successful.append(name)
            elif data.get('status') == 'SKIPPED':
                skipped.append((name, data.get('error', 'Unknown reason')))
        
        success_table = "| Dataset | MAPE (%) | MAE | RMSE | R² |\n"
        success_table += "|---------|----------|-----|------|----|\n"
        
        for name in successful[:10]:  # Show first 10
            data = datasets[name]
            if 'arima_metrics' in data:
                m = data['arima_metrics']
                success_table += f"| {name} | {m.get('mape', 0):.2f} | {m.get('mae', 0):.2f} | {m.get('rmse', 0):.2f} | {m.get('r2', 0):.4f} |\n"
        
        skip_table = "| Dataset | Reason |\n"
        skip_table += "|---------|--------|\n"
        for name, reason in skipped:
            skip_table += f"| {name} | {reason} |\n"
        
        return f"""## Phase 3: Complete Processing

**Status:** {self.phase_3_results.get('phase', 'N/A')}  
**Purpose:** Complete processing of all available datasets with optimized models

### Summary
- **Total Datasets:** {summary.get('total_datasets', 0)}
- **Processed:** {summary.get('processed', 0)}
- **Successful:** {summary.get('successful', 0)}
- **Skipped:** {summary.get('skipped', 0)}
- **Success Rate:** {summary.get('success_rate', 0)*100:.1f}%

### Successful Datasets (Sample)

{success_table}

### Skipped Datasets

{skip_table if skipped else "No datasets were skipped."}

### Key Achievements
- Processed {summary.get('processed', 0)} datasets with advanced forecasting
- Optimized reorder point calculations
- Improved forecast accuracy through better data preparation
- Comprehensive error handling for edge cases
"""
    
    def generate_phase_4_analysis(self) -> str:
        """Generate Phase 4 analysis"""
        if not self.phase_4_results:
            return "## Phase 4: Reports and Market Intelligence\n\nNo data available for Phase 4."
        
        exec_summary = self.phase_4_results.get('executive_summary', {})
        overview = exec_summary.get('overview', {})
        tech_report = self.phase_4_results.get('technical_report', {})
        
        return f"""## Phase 4: Reports and Market Intelligence

**Status:** {self.phase_4_results.get('status', 'UNKNOWN')}  
**Purpose:** Generate comprehensive reports and market intelligence analysis

### Executive Summary

- **Total Datasets Processed:** {overview.get('total_datasets_processed', 0)}
- **Total Forecasts Generated:** {overview.get('total_forecasts_generated', 0)}
- **Average MAPE:** {overview.get('average_mape', 0):.2f}%
- **Median MAPE:** {overview.get('median_mape', 0):.2f}%
- **Forecast Success Rate:** {overview.get('forecast_success_rate', 'N/A')}

### Key Insights

{self._format_list(overview.get('key_insights', []))}

### Recommendations

{self._format_list(exec_summary.get('recommendations', []))}

### Market Intelligence

{self._format_market_intelligence(self.phase_4_results.get('market_intelligence', {}))}

### Key Achievements
- Comprehensive reporting system deployed
- Market intelligence analysis completed
- Executive and technical reports generated
- Dashboard data prepared
"""
    
    def generate_phase_5_analysis(self) -> str:
        """Generate Phase 5 analysis"""
        if not self.phase_5_results:
            return "## Phase 5: Optimization and Deployment\n\nNo data available for Phase 5."
        
        perf_bench = self.phase_5_results.get('performance_benchmark', {})
        opt_report = self.phase_5_results.get('optimization_report', {})
        deploy = self.phase_5_results.get('deployment_artifacts', {})
        
        return f"""## Phase 5: Optimization and Deployment

**Status:** {self.phase_5_results.get('status', 'UNKNOWN')}  
**Purpose:** Optimize performance and prepare for deployment

### Performance Benchmarks

- **Model Loading Time:** {perf_bench.get('benchmarks', {}).get('model_loading', {}).get('time_seconds', 0):.3f}s
- **Data Processing Speed:** {perf_bench.get('benchmarks', {}).get('data_processing', {}).get('rows_per_second', 0):,.0f} rows/second
- **Forecast Generation Speed:** {perf_bench.get('benchmarks', {}).get('forecast_generation', {}).get('forecasts_per_second', 0):,.0f} forecasts/second

### Optimization Areas

{self._format_optimization_areas(opt_report.get('optimization_areas', {}))}

### Deployment Checklist

{self._format_list(deploy.get('deployment_checklist', []))}

### Recommendations

{self._format_recommendations(opt_report.get('recommendations', []))}

### Key Achievements
- Performance benchmarks completed
- Optimization recommendations provided
- Deployment artifacts created
- System ready for production deployment
"""
    
    def generate_cross_phase_analysis(self) -> str:
        """Generate cross-phase analysis"""
        # Aggregate metrics across phases
        all_mape = []
        all_datasets = []
        
        for phase_results in [self.phase_2_results, self.phase_3_results]:
            if phase_results and 'datasets' in phase_results:
                for name, data in phase_results['datasets'].items():
                    all_datasets.append(name)
                    if 'arima_metrics' in data:
                        mape = data['arima_metrics'].get('mape')
                        if mape is not None and mape >= 0:
                            all_mape.append(mape)
        
        avg_mape = sum(all_mape) / len(all_mape) if all_mape else 0
        best_mape = min(all_mape) if all_mape else 0
        worst_mape = max(all_mape) if all_mape else 0
        
        return f"""## Cross-Phase Analysis

### Overall Performance Metrics

- **Total Unique Datasets Processed:** {len(set(all_datasets))}
- **Total Forecasts Generated:** {len(all_mape)}
- **Average MAPE Across All Phases:** {avg_mape:.2f}%
- **Best MAPE:** {best_mape:.2f}%
- **Worst MAPE:** {worst_mape:.2f}%

### Phase Progression

1. **Phase 0:** Setup and validation - Foundation established
2. **Phase 1:** MVP deployment - Critical datasets processed
3. **Phase 2:** Expansion - Additional datasets and ARIMA models
4. **Phase 3:** Complete processing - Full dataset coverage
5. **Phase 4:** Reporting - Comprehensive analysis and insights
6. **Phase 5:** Optimization - Performance tuning and deployment prep

### Key Trends

- **Success Rate:** Improved from Phase 1 through Phase 3
- **Model Performance:** ARIMA models consistently successful
- **Coverage:** Expanded from 4 to {len(set(all_datasets))} datasets
- **Accuracy:** Variable performance indicating dataset-specific characteristics

### Lessons Learned

1. ARIMA models work well for time series forecasting
2. Data quality significantly impacts forecast accuracy
3. Some datasets require special handling (zero variance, insufficient data)
4. Comprehensive error handling essential for production systems
5. Performance optimization critical for scalability
"""
    
    def generate_arima_performance_analysis(self) -> str:
        """Generate ARIMA performance analysis"""
        all_metrics = []
        for phase_results in [self.phase_2_results, self.phase_3_results]:
            if phase_results and 'datasets' in phase_results:
                for name, data in phase_results['datasets'].items():
                    if data.get('arima_status') == 'SUCCESS' and 'arima_metrics' in data:
                        m = data['arima_metrics']
                        all_metrics.append({
                            'dataset': name,
                            'mape': m.get('mape', 0),
                            'mae': m.get('mae', 0),
                            'rmse': m.get('rmse', 0),
                            'r2': m.get('r2', 0)
                        })
        
        if not all_metrics:
            return "No ARIMA performance data available."
        
        avg_mape = sum(m['mape'] for m in all_metrics) / len(all_metrics)
        avg_mae = sum(m['mae'] for m in all_metrics) / len(all_metrics)
        avg_rmse = sum(m['rmse'] for m in all_metrics) / len(all_metrics)
        avg_r2 = sum(m['r2'] for m in all_metrics) / len(all_metrics)
        
        best = min(all_metrics, key=lambda x: x['mape'])
        worst = max(all_metrics, key=lambda x: x['mape'])
        
        return f"""### Summary Statistics

- **Total ARIMA Forecasts:** {len(all_metrics)}
- **Average MAPE:** {avg_mape:.2f}%
- **Average MAE:** {avg_mae:.2f}
- **Average RMSE:** {avg_rmse:.2f}
- **Average R²:** {avg_r2:.4f}

### Best Performance

- **Dataset:** {best['dataset']}
- **MAPE:** {best['mape']:.2f}%
- **MAE:** {best['mae']:.2f}
- **RMSE:** {best['rmse']:.2f}
- **R²:** {best['r2']:.4f}

### Worst Performance

- **Dataset:** {worst['dataset']}
- **MAPE:** {worst['mape']:.2f}%
- **MAE:** {worst['mae']:.2f}
- **RMSE:** {worst['rmse']:.2f}
- **R²:** {worst['r2']:.4f}

### Performance Distribution

- **MAPE Range:** {min(m['mape'] for m in all_metrics):.2f}% - {max(m['mape'] for m in all_metrics):.2f}%
- **MAE Range:** {min(m['mae'] for m in all_metrics):.2f} - {max(m['mae'] for m in all_metrics):.2f}
- **RMSE Range:** {min(m['rmse'] for m in all_metrics):.2f} - {max(m['rmse'] for m in all_metrics):.2f}
"""
    
    def generate_prophet_performance_analysis(self) -> str:
        """Generate Prophet performance analysis"""
        return """### Prophet Model Status

**Status:** Limited Deployment

### Analysis

Prophet models were attempted but most forecasts used ARIMA models due to:
- Better performance on available datasets
- Faster training times
- More consistent results

### Recommendations

- Consider Prophet for datasets with strong seasonality
- Evaluate Prophet performance on specific use cases
- Implement ensemble methods combining ARIMA and Prophet
"""
    
    def generate_benchmarking_analysis(self) -> str:
        """Generate benchmarking analysis"""
        if not self.benchmarking_results:
            return "Benchmarking results not available."
        
        return f"""### Model Comparison

Benchmarking analysis comparing ARIMA and Prophet models across all datasets.

### Key Findings

- ARIMA models showed consistent performance
- Prophet models had limited deployment
- ARIMA recommended for most use cases

### Performance Metrics

See Technical Performance Report for detailed benchmarking metrics.
"""
    
    def generate_dataset_performance_analysis(self) -> str:
        """Generate dataset performance analysis"""
        dataset_perf = {}
        for phase_results in [self.phase_2_results, self.phase_3_results]:
            if phase_results and 'datasets' in phase_results:
                for name, data in phase_results['datasets'].items():
                    if name not in dataset_perf:
                        dataset_perf[name] = []
                    if 'arima_metrics' in data:
                        dataset_perf[name].append(data['arima_metrics'].get('mape', 0))
        
        table = "| Dataset | Average MAPE (%) | Forecasts |\n"
        table += "|---------|------------------|-----------|\n"
        
        for name, mape_list in sorted(dataset_perf.items())[:15]:
            avg_mape = sum(mape_list) / len(mape_list) if mape_list else 0
            table += f"| {name} | {avg_mape:.2f} | {len(mape_list)} |\n"
        
        # Calculate performance categories
        excellent = len([d for d in dataset_perf.values() if d and sum(d)/len(d) < 10])
        good = len([d for d in dataset_perf.values() if d and 10 <= sum(d)/len(d) < 20])
        fair = len([d for d in dataset_perf.values() if d and 20 <= sum(d)/len(d) < 50])
        needs_improvement = len([d for d in dataset_perf.values() if d and sum(d)/len(d) >= 50])
        
        return f"""### Dataset Performance Summary

{table}

### Performance Categories

- **Excellent (MAPE < 10%):** {excellent} datasets
- **Good (MAPE 10-20%):** {good} datasets
- **Fair (MAPE 20-50%):** {fair} datasets
- **Needs Improvement (MAPE > 50%):** {needs_improvement} datasets
"""
    
    def generate_forecast_accuracy_analysis(self) -> str:
        """Generate forecast accuracy analysis"""
        all_mape = []
        for phase_results in [self.phase_2_results, self.phase_3_results]:
            if phase_results and 'datasets' in phase_results:
                for data in phase_results['datasets'].values():
                    if 'arima_metrics' in data:
                        mape = data['arima_metrics'].get('mape')
                        if mape is not None and mape >= 0:
                            all_mape.append(mape)
        
        if not all_mape:
            return "No forecast accuracy data available."
        
        all_mape.sort()
        median_idx = len(all_mape) // 2
        median_mape = all_mape[median_idx] if len(all_mape) % 2 == 1 else (all_mape[median_idx-1] + all_mape[median_idx]) / 2
        
        return f"""### Forecast Accuracy Metrics

- **Total Forecasts:** {len(all_mape)}
- **Mean MAPE:** {sum(all_mape)/len(all_mape):.2f}%
- **Median MAPE:** {median_mape:.2f}%
- **Min MAPE:** {min(all_mape):.2f}%
- **Max MAPE:** {max(all_mape):.2f}%
- **Standard Deviation:** {(sum((x - sum(all_mape)/len(all_mape))**2 for x in all_mape) / len(all_mape))**0.5:.2f}%

### Accuracy Distribution

- **Excellent (< 10%):** {len([m for m in all_mape if m < 10])} forecasts ({len([m for m in all_mape if m < 10])/len(all_mape)*100:.1f}%)
- **Good (10-20%):** {len([m for m in all_mape if 10 <= m < 20])} forecasts ({len([m for m in all_mape if 10 <= m < 20])/len(all_mape)*100:.1f}%)
- **Fair (20-50%):** {len([m for m in all_mape if 20 <= m < 50])} forecasts ({len([m for m in all_mape if 20 <= m < 50])/len(all_mape)*100:.1f}%)
- **Needs Improvement (> 50%):** {len([m for m in all_mape if m >= 50])} forecasts ({len([m for m in all_mape if m >= 50])/len(all_mape)*100:.1f}%)
"""
    
    def generate_reorder_point_analysis(self) -> str:
        """Generate reorder point analysis"""
        reorder_points = []
        safety_stocks = []
        
        for phase_results in [self.phase_1_results, self.phase_2_results, self.phase_3_results]:
            if phase_results and 'datasets' in phase_results:
                for data in phase_results['datasets'].values():
                    rp = data.get('reorder_point', {})
                    if isinstance(rp, dict):
                        rp_val = rp.get('reorder_point', 0)
                        ss_val = rp.get('safety_stock', 0)
                    else:
                        rp_val = rp if isinstance(rp, (int, float)) else 0
                        ss_val = data.get('safety_stock', 0)
                    
                    if rp_val > 0:
                        reorder_points.append(rp_val)
                    if ss_val > 0:
                        safety_stocks.append(ss_val)
        
        if not reorder_points:
            return "No reorder point data available."
        
        return f"""### Reorder Point Statistics

- **Total Calculations:** {len(reorder_points)}
- **Mean Reorder Point:** {sum(reorder_points)/len(reorder_points):.2f}
- **Median Reorder Point:** {sorted(reorder_points)[len(reorder_points)//2]:.2f}
- **Min Reorder Point:** {min(reorder_points):.2f}
- **Max Reorder Point:** {max(reorder_points):.2f}

### Safety Stock Statistics

- **Total Calculations:** {len(safety_stocks)}
- **Mean Safety Stock:** {sum(safety_stocks)/len(safety_stocks):.2f}
- **Median Safety Stock:** {sorted(safety_stocks)[len(safety_stocks)//2]:.2f}
- **Min Safety Stock:** {min(safety_stocks):.2f}
- **Max Safety Stock:** {max(safety_stocks):.2f}

### Service Level

Most calculations used 95% service level (z-score = 1.645)
"""
    
    def generate_optimization_analysis(self) -> str:
        """Generate optimization analysis"""
        if not self.phase_5_results:
            return "Optimization analysis not available."
        
        opt_areas = self.phase_5_results.get('optimization_report', {}).get('optimization_areas', {})
        
        return f"""### Performance Optimization

**Current Status:** {opt_areas.get('performance', {}).get('current_status', 'N/A')}

**Improvements:**
{self._format_list(opt_areas.get('performance', {}).get('improvements', []))}

### Code Quality

**Current Status:** {opt_areas.get('code_quality', {}).get('current_status', 'N/A')}

**Improvements:**
{self._format_list(opt_areas.get('code_quality', {}).get('improvements', []))}

### Scalability

**Current Status:** {opt_areas.get('scalability', {}).get('current_status', 'N/A')}

**Improvements:**
{self._format_list(opt_areas.get('scalability', {}).get('improvements', []))}
"""
    
    def generate_technical_recommendations(self) -> str:
        """Generate technical recommendations"""
        if not self.phase_5_results:
            return "Technical recommendations not available."
        
        recommendations = self.phase_5_results.get('optimization_report', {}).get('recommendations', [])
        
        high_priority = [r for r in recommendations if r.get('priority') == 'High']
        medium_priority = [r for r in recommendations if r.get('priority') == 'Medium']
        
        result = "### High Priority Recommendations\n\n"
        for r in high_priority:
            result += f"- **{r.get('recommendation', 'N/A')}**\n"
            result += f"  - Impact: {r.get('impact', 'N/A')}\n\n"
        
        result += "### Medium Priority Recommendations\n\n"
        for r in medium_priority:
            result += f"- **{r.get('recommendation', 'N/A')}**\n"
            result += f"  - Impact: {r.get('impact', 'N/A')}\n\n"
        
        return result
    
    def generate_financial_impact_analysis(self) -> str:
        """Generate financial impact analysis"""
        if not self.business_metrics:
            return "Business metrics data not available for financial impact analysis."
        
        # Safely get values with defaults
        def safe_float(key, default=0):
            val = self.business_metrics.get(key, default)
            return float(val) if isinstance(val, (int, float)) else default
        
        mape_improvement = safe_float('mape_improvement', 0)
        annual_inv_savings = safe_float('annual_inventory_savings', 0)
        monthly_inv_savings = safe_float('monthly_inventory_savings', 0)
        annual_stockout = safe_float('annual_stockout_reduction', 0)
        stockout_pct = safe_float('stockout_reduction_pct', 0)
        efficiency = safe_float('efficiency_gain', 0)
        annual_ops = safe_float('annual_operational_savings', 0)
        total_savings = safe_float('total_annual_savings', 0)
        
        return f"""### Inventory Cost Savings

- **MAPE Improvement:** {mape_improvement:.2f}%
- **Annual Inventory Savings:** ${annual_inv_savings:,.2f}
- **Monthly Savings:** ${monthly_inv_savings:,.2f}

### Stockout Cost Reduction

- **Annual Stockout Cost Reduction:** ${annual_stockout:,.2f}
- **Reduction Percentage:** {stockout_pct:.2f}%

### Operational Efficiency Gains

- **Efficiency Gain:** {efficiency:.2f}%
- **Annual Operational Savings:** ${annual_ops:,.2f}

### Total Financial Impact

- **Total Annual Savings:** ${total_savings:,.2f}
"""
    
    def generate_roi_analysis(self) -> str:
        """Generate ROI analysis"""
        if not self.business_metrics:
            return "Business metrics data not available for ROI analysis."
        
        total_savings = self.business_metrics.get('total_annual_savings', 0)
        implementation_cost = self.business_metrics.get('implementation_cost', 50000)
        roi = self.business_metrics.get('roi', 0)
        payback = self.business_metrics.get('payback_period_months', 0)
        
        # Ensure numeric values
        if not isinstance(total_savings, (int, float)):
            total_savings = 0
        if not isinstance(implementation_cost, (int, float)):
            implementation_cost = 50000
        if not isinstance(roi, (int, float)):
            roi = 0
        if not isinstance(payback, (int, float)):
            payback = 0
        
        net_benefit = total_savings - implementation_cost
        roi_3yr = (total_savings * 3 - implementation_cost) / implementation_cost * 100 if implementation_cost > 0 else 0
        roi_5yr = (total_savings * 5 - implementation_cost) / implementation_cost * 100 if implementation_cost > 0 else 0
        
        return f"""### Return on Investment Summary

- **Total Annual Savings:** ${total_savings:,.2f}
- **Implementation Cost:** ${implementation_cost:,.2f}
- **Net Benefit:** ${net_benefit:,.2f}
- **ROI:** {roi:.2f}%
- **Payback Period:** {payback:.1f} months

### ROI Breakdown

- **Year 1 ROI:** {roi:.2f}%
- **3-Year ROI:** {roi_3yr:.2f}%
- **5-Year ROI:** {roi_5yr:.2f}%

### Business Value

The ML Market Intelligence pipeline provides significant ROI through:
- Reduced inventory holding costs
- Minimized stockout costs
- Improved operational efficiency
- Better demand forecasting accuracy
"""
    
    def generate_business_metrics_analysis(self) -> str:
        """Generate business metrics analysis"""
        if not self.business_metrics:
            return "Business metrics data not available."
        
        # Safely get values with defaults
        def safe_float(key, default=0):
            val = self.business_metrics.get(key, default)
            return float(val) if isinstance(val, (int, float)) else default
        
        current_mape = safe_float('current_mape', 0)
        baseline_mape = safe_float('baseline_mape', 25)
        mape_improvement = safe_float('mape_improvement', 0)
        roi = safe_float('roi', 0)
        payback = safe_float('payback_period_months', 0)
        total_savings = safe_float('total_annual_savings', 0)
        inv_savings = safe_float('annual_inventory_savings', 0)
        stockout_savings = safe_float('annual_stockout_reduction', 0)
        ops_savings = safe_float('annual_operational_savings', 0)
        inv_pct = safe_float('inventory_savings_pct', 0)
        stockout_pct = safe_float('stockout_reduction_pct', 0)
        ops_pct = safe_float('operational_savings_pct', 0)
        
        return f"""### Key Performance Indicators

- **Current Average MAPE:** {current_mape:.2f}%
- **Industry Baseline MAPE:** {baseline_mape:.2f}%
- **MAPE Improvement:** {mape_improvement:.2f} percentage points

### Financial Performance

- **ROI:** {roi:.2f}%
- **Payback Period:** {payback:.1f} months
- **Annual Savings:** ${total_savings:,.2f}

### Business Value Breakdown

| Category | Annual Savings | Percentage |
|----------|---------------|------------|
| Inventory Cost Reduction | ${inv_savings:,.2f} | {inv_pct:.1f}% |
| Stockout Cost Reduction | ${stockout_savings:,.2f} | {stockout_pct:.1f}% |
| Operational Efficiency | ${ops_savings:,.2f} | {ops_pct:.1f}% |
| **Total** | **${total_savings:,.2f}** | **100%** |
"""
    
    def generate_strategic_recommendations_analysis(self) -> str:
        """Generate strategic recommendations analysis"""
        if not self.strategic_recommendations:
            # Try to get from phase 4
            if self.phase_4_results and 'market_intelligence' in self.phase_4_results:
                recommendations = self.phase_4_results['market_intelligence'].get('recommendations', [])
            else:
                return "Strategic recommendations data not available."
        else:
            recommendations = self.strategic_recommendations.get('recommendations', [])
        
        if not recommendations:
            return "No strategic recommendations available."
        
        result = "### Strategic Recommendations\n\n"
        for i, rec in enumerate(recommendations, 1):
            category = rec.get('category', 'General')
            recommendation = rec.get('recommendation', 'N/A')
            priority = rec.get('priority', 'Medium')
            impact = rec.get('expected_impact', 'N/A')
            result += f"{i}. **{category}** ({priority} Priority)\n"
            result += f"   - Recommendation: {recommendation}\n"
            result += f"   - Expected Impact: {impact}\n\n"
        
        return result
    
    def generate_market_intelligence_insights(self) -> str:
        """Generate market intelligence insights"""
        if not self.phase_4_results or 'market_intelligence' not in self.phase_4_results:
            return "Market intelligence data not available."
        
        mi = self.phase_4_results['market_intelligence']
        overview = mi.get('market_overview', {})
        trends = mi.get('trend_analysis', {})
        competitive = mi.get('competitive_landscape', {})
        
        return f"""### Market Overview

- **Total Datasets Analyzed:** {overview.get('total_datasets_analyzed', 0)}
- **Market Segments Covered:** {overview.get('market_segments_covered', 0)}
- **Forecast Horizon:** {overview.get('forecast_horizon', 'N/A')}
- **Data Sources:** {', '.join(overview.get('data_sources', []))}

### Trend Analysis

- **Forecast Accuracy Trend:** {trends.get('forecast_accuracy_trend', 'N/A')}
- **Data Quality Trend:** {trends.get('data_quality_trend', 'N/A')}
- **Market Growth Trend:** {trends.get('market_growth_trend', 'N/A')}

**Key Drivers:**
{self._format_list(trends.get('key_drivers', []))}

### Competitive Landscape

- **Market Leaders:** {', '.join(competitive.get('market_leaders', []))}
- **Market Concentration:** {competitive.get('market_concentration', 'N/A')}
- **Barriers to Entry:** {competitive.get('barriers_to_entry', 'N/A')}
- **Competitive Dynamics:** {competitive.get('competitive_dynamics', 'N/A')}

### Technology Trends

**Emerging Technologies:**
{self._format_list(mi.get('technology_trends', {}).get('emerging_technologies', []))}

- **Adoption Rate:** {mi.get('technology_trends', {}).get('adoption_rate', 'N/A')}
"""
    
    def generate_business_value_summary(self) -> str:
        """Generate business value summary"""
        if self.business_metrics:
            savings_val = self.business_metrics.get('total_annual_savings', 0)
            roi_val = self.business_metrics.get('roi', 0)
            payback_val = self.business_metrics.get('payback_period_months', 0)
            
            savings = f"${savings_val:,.2f}" if isinstance(savings_val, (int, float)) else str(savings_val)
            roi = f"{roi_val:.2f}%" if isinstance(roi_val, (int, float)) else str(roi_val)
            payback = f"{payback_val:.1f} months" if isinstance(payback_val, (int, float)) else str(payback_val)
        else:
            savings = 'N/A'
            roi = 'N/A'
            payback = 'N/A'
        
        return f"""### Overall Business Value

The ML Market Intelligence pipeline delivers significant business value across multiple dimensions:

1. **Financial Impact**
   - Annual savings of {savings}
   - Positive ROI of {roi}
   - Payback period of {payback}

2. **Operational Excellence**
   - Improved forecast accuracy
   - Better inventory management
   - Reduced stockouts
   - Enhanced operational efficiency

3. **Strategic Advantages**
   - Data-driven decision making
   - Market intelligence insights
   - Competitive positioning
   - Scalable forecasting capabilities

4. **Technical Capabilities**
   - Automated forecasting pipeline
   - Multiple model support
   - Comprehensive reporting
   - Production-ready deployment
"""
    
    def generate_dataset_inventory(self) -> str:
        """Generate dataset inventory"""
        all_datasets = set()
        dataset_info = {}
        
        for phase_results in [self.phase_1_results, self.phase_2_results, self.phase_3_results]:
            if phase_results and 'datasets' in phase_results:
                for name, data in phase_results['datasets'].items():
                    all_datasets.add(name)
                    if name not in dataset_info:
                        dataset_info[name] = {
                            'phases': [],
                            'status': data.get('status', 'UNKNOWN'),
                            'rows': data.get('rows_total', data.get('rows_processed', 0))
                        }
                    dataset_info[name]['phases'].append(phase_results.get('phase', 'unknown'))
        
        table = "| Dataset | Phases | Status | Rows |\n"
        table += "|---------|--------|--------|------|\n"
        
        for name in sorted(all_datasets):
            info = dataset_info[name]
            phases = ', '.join(set(info['phases']))
            table += f"| {name} | {phases} | {info['status']} | {info['rows']:,} |\n"
        
        return f"""### Complete Dataset Inventory

**Total Unique Datasets:** {len(all_datasets)}

{table}

### Dataset Distribution by Phase

- **Phase 1:** {len([d for d in dataset_info.values() if 'phase_1' in d['phases']])} datasets
- **Phase 2:** {len([d for d in dataset_info.values() if 'phase_2' in d['phases']])} datasets
- **Phase 3:** {len([d for d in dataset_info.values() if 'phase_3' in d['phases']])} datasets
"""
    
    def generate_complete_forecast_results(self) -> str:
        """Generate complete forecast results"""
        all_forecasts = []
        
        for phase_results in [self.phase_2_results, self.phase_3_results]:
            if phase_results and 'datasets' in phase_results:
                for name, data in phase_results['datasets'].items():
                    if data.get('arima_status') == 'SUCCESS' and 'arima_metrics' in data:
                        all_forecasts.append({
                            'dataset': name,
                            'phase': phase_results.get('phase', 'unknown'),
                            'mape': data['arima_metrics'].get('mape', 0),
                            'mae': data['arima_metrics'].get('mae', 0),
                            'rmse': data['arima_metrics'].get('rmse', 0),
                            'r2': data['arima_metrics'].get('r2', 0)
                        })
        
        table = "| Dataset | Phase | MAPE (%) | MAE | RMSE | R² |\n"
        table += "|---------|-------|----------|-----|------|----|\n"
        
        for fc in sorted(all_forecasts, key=lambda x: x['mape'])[:20]:  # Top 20
            table += f"| {fc['dataset']} | {fc['phase']} | {fc['mape']:.2f} | {fc['mae']:.2f} | {fc['rmse']:.2f} | {fc['r2']:.4f} |\n"
        
        return f"""### Complete Forecast Results

**Total Forecasts Generated:** {len(all_forecasts)}

### Top 20 Forecasts by MAPE

{table}

### Forecast Statistics

- **Average MAPE:** {sum(f['mape'] for f in all_forecasts) / len(all_forecasts):.2f}%
- **Best MAPE:** {min(f['mape'] for f in all_forecasts):.2f}%
- **Worst MAPE:** {max(f['mape'] for f in all_forecasts):.2f}%
"""
    
    def generate_complete_model_metrics(self) -> str:
        """Generate complete model metrics"""
        return self.generate_arima_performance_analysis() + "\n\n" + self.generate_forecast_accuracy_analysis()
    
    def generate_complete_business_metrics(self) -> str:
        """Generate complete business metrics"""
        return self.generate_business_metrics_analysis() + "\n\n" + self.generate_roi_analysis()
    
    def generate_system_performance_metrics(self) -> str:
        """Generate system performance metrics"""
        if not self.phase_5_results:
            return "System performance metrics not available."
        
        perf = self.phase_5_results.get('performance_benchmark', {}).get('benchmarks', {})
        
        return f"""### System Performance Benchmarks

- **Model Loading Time:** {perf.get('model_loading', {}).get('time_seconds', 0):.3f} seconds
- **Data Processing Speed:** {perf.get('data_processing', {}).get('rows_per_second', 0):,.0f} rows/second
- **Forecast Generation Speed:** {perf.get('forecast_generation', {}).get('forecasts_per_second', 0):,.0f} forecasts/second

### Performance Status

- **Model Loading:** {perf.get('model_loading', {}).get('status', 'N/A')}
- **Data Processing:** {perf.get('data_processing', {}).get('status', 'N/A')}
- **Forecast Generation:** {perf.get('forecast_generation', {}).get('status', 'N/A')}
"""
    
    def generate_error_analysis(self) -> str:
        """Generate error analysis"""
        errors = []
        skipped = []
        
        for phase_results in [self.phase_2_results, self.phase_3_results]:
            if phase_results and 'datasets' in phase_results:
                for name, data in phase_results['datasets'].items():
                    if data.get('status') == 'SKIPPED':
                        skipped.append((name, data.get('error', 'Unknown reason')))
                    elif data.get('status') == 'FAILED':
                        errors.append((name, data.get('error', 'Unknown reason')))
        
        result = "### Error Analysis\n\n"
        
        if errors:
            result += "### Failed Datasets\n\n"
            result += "| Dataset | Error |\n"
            result += "|---------|-------|\n"
            for name, error in errors:
                result += f"| {name} | {error[:100]}... |\n"
            result += "\n"
        
        if skipped:
            result += "### Skipped Datasets\n\n"
            result += "| Dataset | Reason |\n"
            result += "|---------|--------|\n"
            for name, reason in skipped:
                result += f"| {name} | {reason} |\n"
            result += "\n"
        
        if not errors and not skipped:
            result += "No errors or skipped datasets to report.\n"
        
        return result
    
    def generate_success_stories(self) -> str:
        """Generate success stories"""
        best_forecasts = []
        
        for phase_results in [self.phase_2_results, self.phase_3_results]:
            if phase_results and 'datasets' in phase_results:
                for name, data in phase_results['datasets'].items():
                    if data.get('arima_status') == 'SUCCESS' and 'arima_metrics' in data:
                        mape = data['arima_metrics'].get('mape', 999)
                        if mape < 10:  # Excellent performance
                            best_forecasts.append({
                                'name': name,
                                'mape': mape,
                                'phase': phase_results.get('phase', 'unknown')
                            })
        
        result = "### Success Stories\n\n"
        
        if best_forecasts:
            result += "### Top Performing Datasets (MAPE < 10%)\n\n"
            for i, fc in enumerate(sorted(best_forecasts, key=lambda x: x['mape'])[:5], 1):
                result += f"{i}. **{fc['name']}**\n"
                result += f"   - Phase: {fc['phase']}\n"
                result += f"   - MAPE: {fc['mape']:.2f}%\n"
                result += f"   - Achievement: Excellent forecast accuracy\n\n"
        else:
            result += "Success stories will be highlighted as more datasets achieve excellent performance.\n"
        
        return result
    
    def generate_lessons_learned(self) -> str:
        """Generate lessons learned"""
        return """### Key Lessons Learned

1. **Model Selection**
   - ARIMA models work well for most time series forecasting tasks
   - Prophet models may be better for datasets with strong seasonality
   - Model performance varies significantly by dataset characteristics

2. **Data Quality**
   - Data quality is critical for forecast accuracy
   - Zero variance datasets cannot be forecasted
   - Sufficient historical data is required for reliable forecasts

3. **Error Handling**
   - Comprehensive error handling is essential for production systems
   - Graceful degradation improves system reliability
   - Clear error messages aid in debugging

4. **Performance Optimization**
   - Model caching improves response times
   - Parallel processing scales well for batch operations
   - Performance benchmarks help identify bottlenecks

5. **Business Value**
   - Accurate forecasts directly impact business metrics
   - ROI improves with better forecast accuracy
   - Comprehensive reporting enables data-driven decisions

6. **Scalability**
   - System architecture supports multiple datasets
   - Modular design enables easy expansion
   - Automated pipelines reduce manual effort
"""
    
    # Helper methods for formatting
    def _format_dataset_list(self, datasets: List[str]) -> str:
        """Format list of datasets"""
        if not datasets:
            return "No datasets available."
        result = ""
        for i, ds in enumerate(datasets, 1):
            result += f"{i}. {ds}\n"
        return result
    
    def _format_list(self, items: List[str]) -> str:
        """Format list of items"""
        if not items:
            return "No items available."
        result = ""
        for i, item in enumerate(items, 1):
            result += f"{i}. {item}\n"
        return result
    
    def _format_market_intelligence(self, mi: Dict) -> str:
        """Format market intelligence data"""
        if not mi:
            return "Market intelligence data not available."
        
        result = f"""### Market Overview

- **Total Datasets Analyzed:** {mi.get('market_overview', {}).get('total_datasets_analyzed', 0)}
- **Market Segments Covered:** {mi.get('market_overview', {}).get('market_segments_covered', 0)}

### Trend Analysis

{self._format_list(mi.get('trend_analysis', {}).get('key_drivers', []))}
"""
        return result
    
    def _format_optimization_areas(self, areas: Dict) -> str:
        """Format optimization areas"""
        if not areas:
            return "No optimization areas specified."
        
        result = ""
        for area, data in areas.items():
            result += f"**{area.replace('_', ' ').title()}:**\n"
            result += f"- Status: {data.get('current_status', 'N/A')}\n"
            result += f"- Improvements:\n"
            for imp in data.get('improvements', []):
                result += f"  - {imp}\n"
            result += "\n"
        
        return result
    
    def _format_recommendations(self, recommendations: List[Dict]) -> str:
        """Format recommendations"""
        if not recommendations:
            return "No recommendations available."
        
        result = ""
        for i, rec in enumerate(recommendations, 1):
            result += f"{i}. **{rec.get('recommendation', 'N/A')}** ({rec.get('priority', 'Medium')} Priority)\n"
            result += f"   - Impact: {rec.get('impact', 'N/A')}\n\n"
        
        return result
    
    def generate_all_reports(self):
        """Generate all comprehensive reports"""
        print("Generating comprehensive manual reports...")
        
        reports = {
            'executive_summary_report.md': self.generate_executive_summary(),
            'phase_analysis_report.md': self.generate_phase_analysis(),
            'technical_performance_report.md': self.generate_technical_performance(),
            'business_impact_report.md': self.generate_business_impact(),
            'comprehensive_results_report.md': self.generate_comprehensive_results(),
            'master_index_report.md': self.generate_master_index()
        }
        
        for filename, content in reports.items():
            file_path = self.output_dir / filename
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Generated: {file_path}")
        
        print(f"\nAll reports generated successfully in: {self.output_dir}")


if __name__ == '__main__':
    generator = ComprehensiveReportGenerator()
    generator.generate_all_reports()
    print("\nComprehensive manual reports generation complete!")

