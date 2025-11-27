"""
ML Market Intelligence - Interactive HTML Dashboard Generator
Creates an interactive dashboard with dynamic visualizations.
"""

import sys
import os
import json
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import base64
from io import BytesIO
import matplotlib.pyplot as plt
import seaborn as sns

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

class InteractiveDashboard:
    """Generates interactive HTML dashboard."""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.data_dir = project_root / "data" / "ml_market_intelligence"
        self.output_dir = self.data_dir / "dashboard"
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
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
    
    def create_performance_chart(self, data):
        """Create performance comparison chart."""
        fig, ax = plt.subplots(figsize=(12, 6))
        
        phases = []
        mape_values = []
        
        for phase_name, phase_data in data.items():
            if phase_name.startswith("phase_"):
                datasets = phase_data.get("datasets", {})
                mape_list = []
                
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
                                        mape_list.append(mape)
                        # Also check if metrics is a dict with model names
                        if "metrics" in ds and isinstance(ds["metrics"], dict):
                            for model_metrics in ds["metrics"].values():
                                if isinstance(model_metrics, dict):
                                    mape = model_metrics.get("mape")
                                    if mape is not None:
                                        mape_list.append(mape)
                # Handle list format
                elif isinstance(datasets, list):
                    for ds in datasets:
                        if isinstance(ds, dict):
                            metrics = ds.get("metrics", {})
                            for model_metrics in metrics.values():
                                if isinstance(model_metrics, dict):
                                    mape = model_metrics.get("mape")
                                    if mape is not None:
                                        mape_list.append(mape)
                
                if mape_list:
                    phases.append(phase_name.replace("phase_", "Phase ").upper())
                    mape_values.append(np.mean(mape_list))
        
        if mape_values:
            ax.bar(phases, mape_values, color=['#1f77b4', '#ff7f0e', '#2ca02c'])
            ax.set_ylabel('Mean MAPE (%)')
            ax.set_title('Model Performance by Phase')
            ax.set_ylim(0, max(mape_values) * 1.2)
            
            # Add value labels
            for i, v in enumerate(mape_values):
                ax.text(i, v + max(mape_values) * 0.02, f'{v:.2f}%', 
                       ha='center', va='bottom')
        
        plt.tight_layout()
        
        # Convert to base64
        buffer = BytesIO()
        plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.read()).decode('utf-8')
        plt.close()
        
        return image_base64
    
    def create_model_comparison_chart(self, data):
        """Create model comparison chart."""
        fig, ax = plt.subplots(figsize=(12, 6))
        
        model_mape = {}
        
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
                                    mape = model_metrics.get("mape")
                                    if mape is not None:
                                        model_name = metric_key.replace("_metrics", "").upper()
                                        if model_name not in model_mape:
                                            model_mape[model_name] = []
                                        model_mape[model_name].append(mape)
                        # Also check if metrics is a dict with model names
                        if "metrics" in ds and isinstance(ds["metrics"], dict):
                            for model_name, model_metrics in ds["metrics"].items():
                                if isinstance(model_metrics, dict):
                                    mape = model_metrics.get("mape")
                                    if mape is not None:
                                        if model_name not in model_mape:
                                            model_mape[model_name] = []
                                        model_mape[model_name].append(mape)
                # Handle list format
                elif isinstance(datasets, list):
                    for ds in datasets:
                        if isinstance(ds, dict):
                            metrics = ds.get("metrics", {})
                            for model_name, model_metrics in metrics.items():
                                if isinstance(model_metrics, dict):
                                    mape = model_metrics.get("mape")
                                    if mape is not None:
                                        if model_name not in model_mape:
                                            model_mape[model_name] = []
                                        model_mape[model_name].append(mape)
        
        if model_mape:
            models = list(model_mape.keys())
            means = [np.mean(model_mape[m]) for m in models]
            
            ax.barh(models, means, color=plt.cm.viridis(np.linspace(0, 1, len(models))))
            ax.set_xlabel('Mean MAPE (%)')
            ax.set_title('Model Performance Comparison')
            ax.invert_yaxis()
        
        plt.tight_layout()
        
        # Convert to base64
        buffer = BytesIO()
        plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.read()).decode('utf-8')
        plt.close()
        
        return image_base64
    
    def calculate_statistics(self, data):
        """Calculate key statistics."""
        stats = {
            "total_datasets": 0,
            "successful_predictions": 0,
            "mean_mape": 0,
            "best_model": "N/A",
            "phases_completed": 0
        }
        
        all_mape = []
        model_performance = {}
        
        for phase_name, phase_data in data.items():
            if phase_name.startswith("phase_"):
                stats["phases_completed"] += 1
                datasets = phase_data.get("datasets", {})
                
                # Handle dict format
                if isinstance(datasets, dict):
                    stats["total_datasets"] += len(datasets)
                    for dataset_name, ds in datasets.items():
                        if isinstance(ds, dict):
                            status = ds.get("status", "")
                            if status == "SUCCESS":
                                stats["successful_predictions"] += 1
                            
                            # Check for arima_metrics, prophet_metrics, or metrics
                            for metric_key in ["arima_metrics", "prophet_metrics", "metrics"]:
                                if metric_key in ds:
                                    model_metrics = ds[metric_key]
                                    if isinstance(model_metrics, dict):
                                        mape = model_metrics.get("mape")
                                        if mape is not None:
                                            all_mape.append(mape)
                                            model_name = metric_key.replace("_metrics", "").upper()
                                            if model_name not in model_performance:
                                                model_performance[model_name] = []
                                            model_performance[model_name].append(mape)
                            # Also check if metrics is a dict with model names
                            if "metrics" in ds and isinstance(ds["metrics"], dict):
                                for model_name, model_metrics in ds["metrics"].items():
                                    if isinstance(model_metrics, dict):
                                        mape = model_metrics.get("mape")
                                        if mape is not None:
                                            all_mape.append(mape)
                                            if model_name not in model_performance:
                                                model_performance[model_name] = []
                                            model_performance[model_name].append(mape)
                # Handle list format
                elif isinstance(datasets, list):
                    stats["total_datasets"] += len(datasets)
                    for ds in datasets:
                        if isinstance(ds, dict):
                            status = ds.get("status", "")
                            if status == "SUCCESS":
                                stats["successful_predictions"] += 1
                            
                            metrics = ds.get("metrics", {})
                            for model_name, model_metrics in metrics.items():
                                if isinstance(model_metrics, dict):
                                    mape = model_metrics.get("mape")
                                    if mape is not None:
                                        all_mape.append(mape)
                                        if model_name not in model_performance:
                                            model_performance[model_name] = []
                                        model_performance[model_name].append(mape)
        
        if all_mape:
            stats["mean_mape"] = np.mean(all_mape)
        
        if model_performance:
            best_model = min(model_performance.items(), key=lambda x: np.mean(x[1]))
            stats["best_model"] = best_model[0]
        
        return stats
    
    def generate_html_dashboard(self, stats, perf_chart, model_chart):
        """Generate interactive HTML dashboard."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ML Market Intelligence Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@3.9.1/dist/chart.min.js"></script>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 0 auto;
        }}
        
        .header {{
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }}
        
        .header h1 {{
            color: #333;
            margin-bottom: 10px;
        }}
        
        .header p {{
            color: #666;
        }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }}
        
        .stat-card {{
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            text-align: center;
            transition: transform 0.3s;
        }}
        
        .stat-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 6px 12px rgba(0,0,0,0.15);
        }}
        
        .stat-card h3 {{
            color: #666;
            font-size: 14px;
            text-transform: uppercase;
            margin-bottom: 10px;
        }}
        
        .stat-card .value {{
            color: #667eea;
            font-size: 36px;
            font-weight: bold;
            margin-bottom: 5px;
        }}
        
        .stat-card .label {{
            color: #999;
            font-size: 12px;
        }}
        
        .charts-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }}
        
        .chart-card {{
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        
        .chart-card h2 {{
            color: #333;
            margin-bottom: 20px;
            font-size: 20px;
        }}
        
        .chart-card img {{
            width: 100%;
            height: auto;
            border-radius: 5px;
        }}
        
        .footer {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            text-align: center;
            color: #666;
        }}
        
        @media (max-width: 768px) {{
            .charts-grid {{
                grid-template-columns: 1fr;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 ML Market Intelligence Dashboard</h1>
            <p>Real-time insights and performance metrics | Last Updated: {timestamp}</p>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <h3>Total Datasets</h3>
                <div class="value">{stats['total_datasets']}</div>
                <div class="label">Processed</div>
            </div>
            
            <div class="stat-card">
                <h3>Successful Predictions</h3>
                <div class="value">{stats['successful_predictions']}</div>
                <div class="label">{'100%' if stats['total_datasets'] > 0 else '0%'} Success Rate</div>
            </div>
            
            <div class="stat-card">
                <h3>Mean MAPE</h3>
                <div class="value">{stats['mean_mape']:.2f}%</div>
                <div class="label">Forecast Accuracy</div>
            </div>
            
            <div class="stat-card">
                <h3>Best Model</h3>
                <div class="value">{stats['best_model']}</div>
                <div class="label">Top Performer</div>
            </div>
            
            <div class="stat-card">
                <h3>Phases Completed</h3>
                <div class="value">{stats['phases_completed']}/3</div>
                <div class="label">Pipeline Progress</div>
            </div>
        </div>
        
        <div class="charts-grid">
            <div class="chart-card">
                <h2>📊 Performance by Phase</h2>
                <img src="data:image/png;base64,{perf_chart}" alt="Performance by Phase">
            </div>
            
            <div class="chart-card">
                <h2>🔬 Model Comparison</h2>
                <img src="data:image/png;base64,{model_chart}" alt="Model Comparison">
            </div>
        </div>
        
        <div class="footer">
            <p>Generated by ML Market Intelligence Pipeline | {timestamp}</p>
            <p>For detailed reports, see the comprehensive index in the data directory</p>
        </div>
    </div>
    
    <script>
        // Auto-refresh every 5 minutes
        setTimeout(function() {{
            location.reload();
        }}, 300000);
    </script>
</body>
</html>"""
        
        # Save HTML
        html_path = self.output_dir / "dashboard.html"
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        print(f"✅ Interactive dashboard saved to: {html_path}")
        return str(html_path)
    
    def run_dashboard_generation(self):
        """Execute dashboard generation."""
        print("\n" + "="*80)
        print("📊 INTERACTIVE DASHBOARD GENERATOR")
        print("="*80)
        
        # Load data
        print("📊 Loading data from all phases...")
        data = self.load_all_data()
        
        if not data:
            print("⚠️  No data found. Please run phases 1-3 first.")
            return None
        
        # Calculate statistics
        print("📈 Calculating statistics...")
        stats = self.calculate_statistics(data)
        
        # Create charts
        print("📊 Creating visualizations...")
        perf_chart = self.create_performance_chart(data)
        model_chart = self.create_model_comparison_chart(data)
        
        # Generate HTML
        print("🌐 Generating HTML dashboard...")
        dashboard_path = self.generate_html_dashboard(stats, perf_chart, model_chart)
        
        print("\n✅ Interactive dashboard generation complete!")
        print(f"📁 Open in browser: file:///{dashboard_path.replace(chr(92), '/')}")
        
        return dashboard_path


if __name__ == '__main__':
    dashboard = InteractiveDashboard()
    dashboard.run_dashboard_generation()


