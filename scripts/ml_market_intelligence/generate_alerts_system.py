"""
ML Market Intelligence - Alerts and Monitoring System
Generates alerts for anomalies, performance issues, and critical events.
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

class AlertsSystem:
    """Generates alerts for monitoring and anomaly detection."""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.data_dir = project_root / "data" / "ml_market_intelligence"
        self.output_dir = self.data_dir / "alerts"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Alert thresholds
        self.thresholds = {
            "high_mape": 20.0,  # MAPE > 20% is concerning
            "critical_mape": 30.0,  # MAPE > 30% is critical
            "low_r2": 0.5,  # R² < 0.5 is poor
            "data_quality": 0.8,  # Data quality score threshold
        }
    
    def load_all_data(self):
        """Load data from all phases."""
        data = {}
        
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
        
        return data
    
    def detect_performance_alerts(self, data):
        """Detect performance-related alerts."""
        alerts = []
        
        for phase_name, phase_data in data.items():
            if phase_name.startswith("phase_"):
                datasets = phase_data.get("datasets", {})
                
                # Handle dict format
                if isinstance(datasets, dict):
                    for dataset_name, ds in datasets.items():
                        # Check for arima_metrics, prophet_metrics, or metrics
                        for metric_key in ["arima_metrics", "prophet_metrics", "metrics"]:
                            if metric_key in ds:
                                model_metrics = ds[metric_key]
                                if isinstance(model_metrics, dict):
                                    model_name = metric_key.replace("_metrics", "").upper()
                                    mape = model_metrics.get("mape")
                                    r2 = model_metrics.get("r2")
                                    
                                    # High MAPE alert
                                    if mape is not None:
                                        if mape > self.thresholds["critical_mape"]:
                                            alerts.append({
                                                "severity": "CRITICAL",
                                                "category": "Performance",
                                                "dataset": dataset_name,
                                                "model": model_name,
                                                "metric": "MAPE",
                                                "value": mape,
                                                "threshold": self.thresholds["critical_mape"],
                                                "message": f"Critical MAPE ({mape:.2f}%) exceeds threshold ({self.thresholds['critical_mape']}%)",
                                                "recommendation": "Immediate model review and retraining required"
                                            })
                                        elif mape > self.thresholds["high_mape"]:
                                            alerts.append({
                                                "severity": "HIGH",
                                                "category": "Performance",
                                                "dataset": dataset_name,
                                                "model": model_name,
                                                "metric": "MAPE",
                                                "value": mape,
                                                "threshold": self.thresholds["high_mape"],
                                                "message": f"High MAPE ({mape:.2f}%) exceeds threshold ({self.thresholds['high_mape']}%)",
                                                "recommendation": "Review model performance and consider alternative models"
                                            })
                                    
                                    # Low R² alert
                                    if r2 is not None and r2 < self.thresholds["low_r2"]:
                                        alerts.append({
                                            "severity": "MEDIUM",
                                            "category": "Performance",
                                            "dataset": dataset_name,
                                            "model": model_name,
                                            "metric": "R²",
                                            "value": r2,
                                            "threshold": self.thresholds["low_r2"],
                                            "message": f"Low R² ({r2:.4f}) below threshold ({self.thresholds['low_r2']})",
                                            "recommendation": "Model may not be capturing data patterns effectively"
                                        })
                        # Also check if metrics is a dict with model names
                        if "metrics" in ds and isinstance(ds["metrics"], dict):
                            for model_name, model_metrics in ds["metrics"].items():
                                if isinstance(model_metrics, dict):
                                    mape = model_metrics.get("mape")
                                    r2 = model_metrics.get("r2")
                                    
                                    # High MAPE alert
                                    if mape is not None:
                                        if mape > self.thresholds["critical_mape"]:
                                            alerts.append({
                                                "severity": "CRITICAL",
                                                "category": "Performance",
                                                "dataset": dataset_name,
                                                "model": model_name,
                                                "metric": "MAPE",
                                                "value": mape,
                                                "threshold": self.thresholds["critical_mape"],
                                                "message": f"Critical MAPE ({mape:.2f}%) exceeds threshold ({self.thresholds['critical_mape']}%)",
                                                "recommendation": "Immediate model review and retraining required"
                                            })
                                        elif mape > self.thresholds["high_mape"]:
                                            alerts.append({
                                                "severity": "HIGH",
                                                "category": "Performance",
                                                "dataset": dataset_name,
                                                "model": model_name,
                                                "metric": "MAPE",
                                                "value": mape,
                                                "threshold": self.thresholds["high_mape"],
                                                "message": f"High MAPE ({mape:.2f}%) exceeds threshold ({self.thresholds['high_mape']}%)",
                                                "recommendation": "Review model performance and consider alternative models"
                                            })
                                    
                                    # Low R² alert
                                    if r2 is not None and r2 < self.thresholds["low_r2"]:
                                        alerts.append({
                                            "severity": "MEDIUM",
                                            "category": "Performance",
                                            "dataset": dataset_name,
                                            "model": model_name,
                                            "metric": "R²",
                                            "value": r2,
                                            "threshold": self.thresholds["low_r2"],
                                            "message": f"Low R² ({r2:.4f}) below threshold ({self.thresholds['low_r2']})",
                                            "recommendation": "Model may not be capturing data patterns effectively"
                                        })
                # Handle list format
                elif isinstance(datasets, list):
                    for ds in datasets:
                        if isinstance(ds, dict):
                            dataset_name = ds.get("dataset_name", "unknown")
                            metrics = ds.get("metrics", {})
                            
                            for model_name, model_metrics in metrics.items():
                                if isinstance(model_metrics, dict):
                                    mape = model_metrics.get("mape")
                                    r2 = model_metrics.get("r2")
                                    
                                    # High MAPE alert
                                    if mape is not None:
                                        if mape > self.thresholds["critical_mape"]:
                                            alerts.append({
                                                "severity": "CRITICAL",
                                                "category": "Performance",
                                                "dataset": dataset_name,
                                                "model": model_name,
                                                "metric": "MAPE",
                                                "value": mape,
                                                "threshold": self.thresholds["critical_mape"],
                                                "message": f"Critical MAPE ({mape:.2f}%) exceeds threshold ({self.thresholds['critical_mape']}%)",
                                                "recommendation": "Immediate model review and retraining required"
                                            })
                                        elif mape > self.thresholds["high_mape"]:
                                            alerts.append({
                                                "severity": "HIGH",
                                                "category": "Performance",
                                                "dataset": dataset_name,
                                                "model": model_name,
                                                "metric": "MAPE",
                                                "value": mape,
                                                "threshold": self.thresholds["high_mape"],
                                                "message": f"High MAPE ({mape:.2f}%) exceeds threshold ({self.thresholds['high_mape']}%)",
                                                "recommendation": "Review model performance and consider alternative models"
                                            })
                                    
                                    # Low R² alert
                                    if r2 is not None and r2 < self.thresholds["low_r2"]:
                                        alerts.append({
                                            "severity": "MEDIUM",
                                            "category": "Performance",
                                            "dataset": dataset_name,
                                            "model": model_name,
                                            "metric": "R²",
                                            "value": r2,
                                            "threshold": self.thresholds["low_r2"],
                                            "message": f"Low R² ({r2:.4f}) below threshold ({self.thresholds['low_r2']})",
                                            "recommendation": "Model may not be capturing data patterns effectively"
                                        })
        
        return alerts
    
    def detect_data_quality_alerts(self, data):
        """Detect data quality issues."""
        alerts = []
        
        for phase_name, phase_data in data.items():
            if phase_name.startswith("phase_"):
                datasets = phase_data.get("datasets", {})
                
                # Handle dict format
                if isinstance(datasets, dict):
                    for dataset_name, ds in datasets.items():
                        if isinstance(ds, dict):
                            status = ds.get("status", "")
                            
                            # Failed processing alert
                            if status != "SUCCESS":
                                alerts.append({
                                    "severity": "HIGH",
                                    "category": "Data Quality",
                                    "dataset": dataset_name,
                                    "model": "N/A",
                                    "metric": "Processing Status",
                                    "value": status,
                                    "threshold": "SUCCESS",
                                    "message": f"Dataset processing failed with status: {status}",
                                    "recommendation": "Review data quality and preprocessing steps"
                                })
                # Handle list format
                elif isinstance(datasets, list):
                    for ds in datasets:
                        if isinstance(ds, dict):
                            dataset_name = ds.get("dataset_name", "unknown")
                            status = ds.get("status", "")
                            
                            # Failed processing alert
                            if status != "SUCCESS":
                                alerts.append({
                                    "severity": "HIGH",
                                    "category": "Data Quality",
                                    "dataset": dataset_name,
                                    "model": "N/A",
                                    "metric": "Processing Status",
                                    "value": status,
                                    "threshold": "SUCCESS",
                                    "message": f"Dataset processing failed with status: {status}",
                                    "recommendation": "Review data quality and preprocessing steps"
                                })
        
        return alerts
    
    def detect_trend_alerts(self, data):
        """Detect concerning trends."""
        alerts = []
        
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
                    phase_mape[phase_name] = np.mean(mape_values)
        
        # Check for declining performance
        phases = ["phase_1", "phase_2", "phase_3"]
        phase_means = [phase_mape.get(p, np.nan) for p in phases]
        valid_means = [x for x in phase_means if not np.isnan(x)]
        
        if len(valid_means) >= 2:
            if valid_means[-1] > valid_means[0] * 1.2:  # 20% increase
                alerts.append({
                    "severity": "MEDIUM",
                    "category": "Trend",
                    "dataset": "All",
                    "model": "All",
                    "metric": "Performance Trend",
                    "value": f"Phase 1: {valid_means[0]:.2f}%, Latest: {valid_means[-1]:.2f}%",
                    "threshold": "20% increase",
                    "message": "Performance declining across phases",
                    "recommendation": "Investigate root cause of performance degradation"
                })
        
        return alerts
    
    def generate_alerts_report(self, all_alerts):
        """Generate comprehensive alerts report."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Group alerts by severity
        critical = [a for a in all_alerts if a["severity"] == "CRITICAL"]
        high = [a for a in all_alerts if a["severity"] == "HIGH"]
        medium = [a for a in all_alerts if a["severity"] == "MEDIUM"]
        low = [a for a in all_alerts if a["severity"] == "LOW"]
        
        content = f"""# Alerts and Monitoring Report

**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Total Alerts:** {len(all_alerts)}  
**Critical:** {len(critical)} | **High:** {len(high)} | **Medium:** {len(medium)} | **Low:** {len(low)}

---

## Executive Summary

This report identifies alerts, anomalies, and issues requiring attention in the ML Market Intelligence pipeline.

### Alert Summary

- 🔴 **Critical Alerts:** {len(critical)} - Immediate action required
- 🟠 **High Priority Alerts:** {len(high)} - Action required soon
- 🟡 **Medium Priority Alerts:** {len(medium)} - Monitor and address
- 🟢 **Low Priority Alerts:** {len(low)} - Informational

---

## Critical Alerts

"""
        
        if critical:
            for i, alert in enumerate(critical, 1):
                content += f"""
### {i}. {alert.get('category', 'Alert')} - {alert.get('dataset', 'Unknown')}

**Severity:** 🔴 CRITICAL  
**Model:** {alert.get('model', 'N/A')}  
**Metric:** {alert.get('metric', 'N/A')}  
**Value:** {alert.get('value', 'N/A')}  
**Threshold:** {alert.get('threshold', 'N/A')}  

**Message:** {alert.get('message', '')}  

**Recommendation:** {alert.get('recommendation', '')}  

"""
        else:
            content += "\n✅ No critical alerts detected.\n\n"
        
        content += "\n---\n\n## High Priority Alerts\n\n"
        
        if high:
            for i, alert in enumerate(high, 1):
                content += f"""
### {i}. {alert.get('category', 'Alert')} - {alert.get('dataset', 'Unknown')}

**Severity:** 🟠 HIGH  
**Model:** {alert.get('model', 'N/A')}  
**Metric:** {alert.get('metric', 'N/A')}  
**Value:** {alert.get('value', 'N/A')}  
**Threshold:** {alert.get('threshold', 'N/A')}  

**Message:** {alert.get('message', '')}  

**Recommendation:** {alert.get('recommendation', '')}  

"""
        else:
            content += "\n✅ No high priority alerts detected.\n\n"
        
        content += "\n---\n\n## Medium Priority Alerts\n\n"
        
        if medium:
            for i, alert in enumerate(medium[:10], 1):  # Limit to top 10
                content += f"""
### {i}. {alert.get('category', 'Alert')} - {alert.get('dataset', 'Unknown')}

**Severity:** 🟡 MEDIUM  
**Model:** {alert.get('model', 'N/A')}  
**Metric:** {alert.get('metric', 'N/A')}  
**Value:** {alert.get('value', 'N/A')}  

**Message:** {alert.get('message', '')}  

**Recommendation:** {alert.get('recommendation', '')}  

"""
        else:
            content += "\n✅ No medium priority alerts detected.\n\n"
        
        content += f"""

---

## Alert Statistics

### By Category

"""
        
        category_counts = {}
        for alert in all_alerts:
            category = alert.get("category", "Unknown")
            category_counts[category] = category_counts.get(category, 0) + 1
        
        for category, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True):
            content += f"- **{category}:** {count} alerts\n"
        
        content += f"""

### By Severity

- **Critical:** {len(critical)}
- **High:** {len(high)}
- **Medium:** {len(medium)}
- **Low:** {len(low)}

---

## Recommendations

### Immediate Actions

"""
        
        if critical or high:
            content += "1. Address all critical and high priority alerts immediately\n"
            content += "2. Review model performance for affected datasets\n"
            content += "3. Investigate root causes of performance issues\n"
        else:
            content += "✅ No immediate actions required.\n"
        
        content += f"""

### Ongoing Monitoring

1. Set up automated alert monitoring
2. Review alerts weekly
3. Track alert trends over time
4. Update thresholds based on business requirements

---

**Report Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Generated by:** ML Market Intelligence - Alerts and Monitoring System
"""
        
        # Save report
        report_path = self.output_dir / f"alerts_report_{timestamp}.md"
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(content)
        
        # Save JSON
        alerts_data = {
            "timestamp": datetime.now().isoformat(),
            "total_alerts": len(all_alerts),
            "alerts_by_severity": {
                "critical": len(critical),
                "high": len(high),
                "medium": len(medium),
                "low": len(low)
            },
            "alerts": all_alerts
        }
        
        json_path = self.output_dir / f"alerts_data_{timestamp}.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(alerts_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Alerts report saved to: {report_path}")
        
        return {
            "report_path": str(report_path),
            "json_path": str(json_path),
            "total_alerts": len(all_alerts),
            "critical": len(critical),
            "high": len(high)
        }
    
    def run_alerts_analysis(self):
        """Execute complete alerts analysis."""
        print("\n" + "="*80)
        print("🚨 ALERTS AND MONITORING SYSTEM")
        print("="*80)
        
        # Load data
        print("📊 Loading data from all phases...")
        data = self.load_all_data()
        
        if not data:
            print("⚠️  No data found. Please run phases 1-3 first.")
            return None
        
        # Detect alerts
        print("🔍 Detecting alerts...")
        all_alerts = []
        all_alerts.extend(self.detect_performance_alerts(data))
        all_alerts.extend(self.detect_data_quality_alerts(data))
        all_alerts.extend(self.detect_trend_alerts(data))
        
        # Generate report
        print("📝 Generating alerts report...")
        report_info = self.generate_alerts_report(all_alerts)
        
        print("\n✅ Alerts analysis complete!")
        if report_info["critical"] > 0 or report_info["high"] > 0:
            print(f"⚠️  {report_info['critical']} critical and {report_info['high']} high priority alerts detected!")
        
        return report_info


if __name__ == '__main__':
    alerts = AlertsSystem()
    alerts.run_alerts_analysis()


