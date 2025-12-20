"""
ML Market Intelligence - Real-Time Monitoring System
Monitors model performance and data quality in real-time.
"""

import sys
import os
import json
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import time

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

class RealTimeMonitoring:
    """Real-time monitoring system for ML pipeline."""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.data_dir = project_root / "data" / "ml_market_intelligence"
        self.monitoring_dir = self.data_dir / "realtime_monitoring"
        self.monitoring_dir.mkdir(parents=True, exist_ok=True)
        
        self.metrics_file = self.monitoring_dir / "monitoring_metrics.json"
        self.alerts_file = self.monitoring_dir / "monitoring_alerts.json"
        
        # Monitoring thresholds
        self.thresholds = {
            "mape_increase": 5.0,  # Alert if MAPE increases by 5%
            "data_quality_drop": 0.1,  # Alert if data quality drops by 10%
            "prediction_latency": 60,  # Alert if prediction takes > 60 seconds
            "error_rate": 0.05  # Alert if error rate > 5%
        }
    
    def load_baseline_metrics(self) -> Dict[str, Any]:
        """Load baseline metrics for comparison."""
        baseline_file = self.monitoring_dir / "baseline_metrics.json"
        
        if baseline_file.exists():
            with open(baseline_file, "r", encoding="utf-8") as f:
                return json.load(f)
        
        # Create baseline from historical data
        return self.create_baseline_from_history()
    
    def create_baseline_from_history(self) -> Dict[str, Any]:
        """Create baseline metrics from historical results."""
        baseline = {
            "average_mape": 0,
            "average_mae": 0,
            "average_rmse": 0,
            "average_r2": 0,
            "data_quality_score": 1.0,
            "timestamp": datetime.now().isoformat()
        }
        
        # Load from phase results
        phase_files = [
            self.data_dir / "phase_3_complete" / "reports" / "phase_3_complete_results.json"
        ]
        
        all_mape = []
        all_mae = []
        all_rmse = []
        all_r2 = []
        
        for phase_file in phase_files:
            if phase_file.exists():
                with open(phase_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    datasets = data.get("datasets", {})
                    
                    if isinstance(datasets, dict):
                        for ds_name, ds in datasets.items():
                            if ds.get("status") == "SUCCESS":
                                for metric_key in ["arima_metrics", "prophet_metrics", "metrics"]:
                                    if metric_key in ds:
                                        metrics = ds[metric_key]
                                        if isinstance(metrics, dict):
                                            if metrics.get("mape") is not None:
                                                all_mape.append(metrics["mape"])
                                            if metrics.get("mae") is not None:
                                                all_mae.append(metrics["mae"])
                                            if metrics.get("rmse") is not None:
                                                all_rmse.append(metrics["rmse"])
                                            if metrics.get("r2") is not None:
                                                all_r2.append(metrics["r2"])
        
        if all_mape:
            baseline["average_mape"] = np.mean(all_mape)
            baseline["average_mae"] = np.mean(all_mae) if all_mae else 0
            baseline["average_rmse"] = np.mean(all_rmse) if all_rmse else 0
            baseline["average_r2"] = np.mean(all_r2) if all_r2 else 0
        
        # Save baseline
        baseline_file = self.monitoring_dir / "baseline_metrics.json"
        with open(baseline_file, "w", encoding="utf-8") as f:
            json.dump(baseline, f, indent=2, ensure_ascii=False)
        
        return baseline
    
    def check_performance_degradation(self, current_metrics: Dict[str, float], baseline: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check for performance degradation."""
        alerts = []
        
        current_mape = current_metrics.get("mape", 0)
        baseline_mape = baseline.get("average_mape", 0)
        
        if baseline_mape > 0:
            mape_increase = current_mape - baseline_mape
            mape_increase_percent = (mape_increase / baseline_mape) * 100
            
            if mape_increase_percent > self.thresholds["mape_increase"]:
                alerts.append({
                    "type": "PERFORMANCE_DEGRADATION",
                    "severity": "HIGH",
                    "metric": "MAPE",
                    "current": current_mape,
                    "baseline": baseline_mape,
                    "increase": mape_increase_percent,
                    "message": f"MAPE increased by {mape_increase_percent:.2f}% from baseline",
                    "timestamp": datetime.now().isoformat()
                })
        
        return alerts
    
    def check_data_quality(self, data_quality_score: float, baseline: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check data quality."""
        alerts = []
        
        baseline_quality = baseline.get("data_quality_score", 1.0)
        quality_drop = baseline_quality - data_quality_score
        
        if quality_drop > self.thresholds["data_quality_drop"]:
            alerts.append({
                "type": "DATA_QUALITY_DROP",
                "severity": "MEDIUM",
                "current": data_quality_score,
                "baseline": baseline_quality,
                "drop": quality_drop,
                "message": f"Data quality dropped by {quality_drop*100:.2f}%",
                "timestamp": datetime.now().isoformat()
            })
        
        return alerts
    
    def monitor_current_performance(self) -> Dict[str, Any]:
        """Monitor current performance metrics."""
        # Load latest results
        phase_file = self.data_dir / "phase_3_complete" / "reports" / "phase_3_complete_results.json"
        
        current_metrics = {
            "mape": 0,
            "mae": 0,
            "rmse": 0,
            "r2": 0,
            "datasets_processed": 0,
            "success_rate": 0
        }
        
        if phase_file.exists():
            with open(phase_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                datasets = data.get("datasets", {})
                
                if isinstance(datasets, dict):
                    all_mape = []
                    all_mae = []
                    all_rmse = []
                    all_r2 = []
                    successful = 0
                    
                    for ds_name, ds in datasets.items():
                        current_metrics["datasets_processed"] += 1
                        if ds.get("status") == "SUCCESS":
                            successful += 1
                            
                            for metric_key in ["arima_metrics", "prophet_metrics", "metrics"]:
                                if metric_key in ds:
                                    metrics = ds[metric_key]
                                    if isinstance(metrics, dict):
                                        if metrics.get("mape") is not None:
                                            all_mape.append(metrics["mape"])
                                        if metrics.get("mae") is not None:
                                            all_mae.append(metrics["mae"])
                                        if metrics.get("rmse") is not None:
                                            all_rmse.append(metrics["rmse"])
                                        if metrics.get("r2") is not None:
                                            all_r2.append(metrics["r2"])
                    
                    if all_mape:
                        current_metrics["mape"] = np.mean(all_mape)
                        current_metrics["mae"] = np.mean(all_mae) if all_mae else 0
                        current_metrics["rmse"] = np.mean(all_rmse) if all_rmse else 0
                        current_metrics["r2"] = np.mean(all_r2) if all_r2 else 0
                    
                    if current_metrics["datasets_processed"] > 0:
                        current_metrics["success_rate"] = (successful / current_metrics["datasets_processed"]) * 100
        
        current_metrics["timestamp"] = datetime.now().isoformat()
        return current_metrics
    
    def run_monitoring_cycle(self) -> Dict[str, Any]:
        """Run a single monitoring cycle."""
        print(f"\n🔍 Monitoring cycle - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Load baseline
        baseline = self.load_baseline_metrics()
        
        # Monitor current performance
        current_metrics = self.monitor_current_performance()
        
        # Check for issues
        alerts = []
        alerts.extend(self.check_performance_degradation(current_metrics, baseline))
        alerts.extend(self.check_data_quality(1.0, baseline))  # Assume data quality = 1.0 for now
        
        # Save metrics
        metrics_history = []
        if self.metrics_file.exists():
            with open(self.metrics_file, "r", encoding="utf-8") as f:
                metrics_history = json.load(f)
        
        metrics_history.append(current_metrics)
        # Keep last 1000 entries
        metrics_history = metrics_history[-1000:]
        
        with open(self.metrics_file, "w", encoding="utf-8") as f:
            json.dump(metrics_history, f, indent=2, ensure_ascii=False)
        
        # Save alerts
        if alerts:
            alerts_history = []
            if self.alerts_file.exists():
                with open(self.alerts_file, "r", encoding="utf-8") as f:
                    alerts_history = json.load(f)
            
            alerts_history.extend(alerts)
            alerts_history = alerts_history[-500:]  # Keep last 500 alerts
            
            with open(self.alerts_file, "w", encoding="utf-8") as f:
                json.dump(alerts_history, f, indent=2, ensure_ascii=False)
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "current_metrics": current_metrics,
            "baseline": baseline,
            "alerts": alerts,
            "status": "HEALTHY" if len(alerts) == 0 else "ALERTS"
        }
        
        if alerts:
            print(f"⚠️  {len(alerts)} alert(s) detected")
            for alert in alerts:
                print(f"   - {alert['type']}: {alert['message']}")
        else:
            print("✅ System healthy - no alerts")
        
        return result
    
    def generate_monitoring_dashboard(self) -> str:
        """Generate monitoring dashboard HTML."""
        dashboard_path = self.monitoring_dir / "monitoring_dashboard.html"
        
        # Load latest metrics
        current_metrics = self.monitor_current_performance()
        baseline = self.load_baseline_metrics()
        
        # Load recent alerts
        alerts = []
        if self.alerts_file.exists():
            with open(self.alerts_file, "r", encoding="utf-8") as f:
                all_alerts = json.load(f)
                alerts = all_alerts[-10:]  # Last 10 alerts
        
        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Real-Time Monitoring Dashboard</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
            background: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}
        .header {{
            background: white;
            padding: 20px;
            border-radius: 5px;
            margin-bottom: 20px;
        }}
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }}
        .metric-card {{
            background: white;
            padding: 20px;
            border-radius: 5px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .metric-value {{
            font-size: 32px;
            font-weight: bold;
            color: #333;
        }}
        .metric-label {{
            color: #666;
            margin-top: 5px;
        }}
        .alerts-section {{
            background: white;
            padding: 20px;
            border-radius: 5px;
        }}
        .alert {{
            padding: 10px;
            margin: 10px 0;
            border-left: 4px solid #ff6b6b;
            background: #ffe0e0;
        }}
        .alert.high {{
            border-color: #ff6b6b;
        }}
        .alert.medium {{
            border-color: #ffa500;
        }}
        .status-healthy {{
            color: #4caf50;
        }}
        .status-alerts {{
            color: #ff6b6b;
        }}
    </style>
    <script>
        setTimeout(function() {{
            location.reload();
        }}, 60000); // Auto-refresh every minute
    </script>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔍 Real-Time Monitoring Dashboard</h1>
            <p>Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p>Status: <span class="status-{'healthy' if len(alerts) == 0 else 'alerts'}">
                {'✅ HEALTHY' if len(alerts) == 0 else '⚠️ ALERTS DETECTED'}
            </span></p>
        </div>
        
        <div class="metrics-grid">
            <div class="metric-card">
                <div class="metric-value">{current_metrics.get('mape', 0):.2f}%</div>
                <div class="metric-label">Current MAPE</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{baseline.get('average_mape', 0):.2f}%</div>
                <div class="metric-label">Baseline MAPE</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{current_metrics.get('success_rate', 0):.1f}%</div>
                <div class="metric-label">Success Rate</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{current_metrics.get('datasets_processed', 0)}</div>
                <div class="metric-label">Datasets Processed</div>
            </div>
        </div>
        
        <div class="alerts-section">
            <h2>Recent Alerts ({len(alerts)})</h2>
            {"".join([f'<div class="alert {alert.get("severity", "").lower()}"><strong>{alert.get("type", "")}</strong>: {alert.get("message", "")}</div>' for alert in alerts]) if alerts else '<p>No alerts - system healthy</p>'}
        </div>
    </div>
</body>
</html>"""
        
        with open(dashboard_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        print(f"✅ Monitoring dashboard saved to: {dashboard_path}")
        return str(dashboard_path)
    
    def run_continuous_monitoring(self, interval_seconds: int = 300):
        """Run continuous monitoring."""
        print("\n" + "="*80)
        print("🔍 REAL-TIME MONITORING SYSTEM")
        print("="*80)
        print(f"Monitoring interval: {interval_seconds} seconds")
        print("Press Ctrl+C to stop")
        print("="*80 + "\n")
        
        try:
            while True:
                self.run_monitoring_cycle()
                self.generate_monitoring_dashboard()
                time.sleep(interval_seconds)
        except KeyboardInterrupt:
            print("\n\n⏹️  Monitoring stopped by user")


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Real-Time Monitoring System')
    parser.add_argument('--once', action='store_true', help='Run once instead of continuous')
    parser.add_argument('--interval', type=int, default=300, help='Monitoring interval in seconds')
    
    args = parser.parse_args()
    
    monitor = RealTimeMonitoring()
    
    if args.once:
        monitor.run_monitoring_cycle()
        monitor.generate_monitoring_dashboard()
    else:
        monitor.run_continuous_monitoring(interval_seconds=args.interval)






































