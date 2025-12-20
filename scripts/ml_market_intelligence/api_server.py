"""
ML Market Intelligence - REST API Server
Provides REST API access to reports, data, and metrics.
"""

import sys
import os
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
from flask import Flask, jsonify, request, send_file
from flask_cors import CORS

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

class APIServer:
    """REST API server for ML Market Intelligence."""
    
    def __init__(self):
        self.data_dir = project_root / "data" / "ml_market_intelligence"
        self.setup_routes()
    
    def setup_routes(self):
        """Setup API routes."""
        
        @app.route('/api/health', methods=['GET'])
        def health():
            """Health check endpoint."""
            return jsonify({
                "status": "healthy",
                "timestamp": datetime.now().isoformat(),
                "service": "ML Market Intelligence API"
            })
        
        @app.route('/api/phases', methods=['GET'])
        def get_phases():
            """Get list of all phases."""
            phases = []
            for phase_dir in ["phase_1_mvp", "phase_2_expansion", "phase_3_complete"]:
                phase_path = self.data_dir / phase_dir / "reports"
                if phase_path.exists():
                    phases.append({
                        "name": phase_dir,
                        "path": str(phase_path.relative_to(self.data_dir))
                    })
            return jsonify({"phases": phases})
        
        @app.route('/api/phases/<phase_name>/results', methods=['GET'])
        def get_phase_results(phase_name):
            """Get results for a specific phase."""
            result_file = self.data_dir / phase_name / "reports" / f"{phase_name}_results.json"
            
            if not result_file.exists():
                # Try enhanced results
                result_file = self.data_dir / phase_name / "reports" / f"{phase_name}_enhanced_results.json"
            
            if result_file.exists():
                with open(result_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                return jsonify(data)
            else:
                return jsonify({"error": "Phase results not found"}), 404
        
        @app.route('/api/datasets', methods=['GET'])
        def get_datasets():
            """Get list of all datasets across phases."""
            datasets = {}
            
            for phase_dir in ["phase_1_mvp", "phase_2_expansion", "phase_3_complete"]:
                result_file = self.data_dir / phase_dir / "reports" / f"{phase_dir}_results.json"
                if not result_file.exists():
                    result_file = self.data_dir / phase_dir / "reports" / f"{phase_dir}_enhanced_results.json"
                
                if result_file.exists():
                    with open(result_file, "r", encoding="utf-8") as f:
                        phase_data = json.load(f)
                    
                    phase_datasets = phase_data.get("datasets", {})
                    if isinstance(phase_datasets, dict):
                        for ds_name, ds_data in phase_datasets.items():
                            if ds_name not in datasets:
                                datasets[ds_name] = {
                                    "name": ds_name,
                                    "phases": []
                                }
                            datasets[ds_name]["phases"].append({
                                "phase": phase_dir,
                                "status": ds_data.get("status", "unknown"),
                                "metrics": ds_data.get("arima_metrics") or ds_data.get("prophet_metrics") or {}
                            })
            
            return jsonify({"datasets": list(datasets.values())})
        
        @app.route('/api/models/benchmark', methods=['GET'])
        def get_model_benchmark():
            """Get model benchmarking data."""
            benchmark_file = self.data_dir / "benchmarking" / "model_rankings_*.json"
            
            # Find latest benchmark file
            benchmark_files = list(self.data_dir.glob("benchmarking/model_rankings_*.json"))
            if benchmark_files:
                latest_file = max(benchmark_files, key=lambda p: p.stat().st_mtime)
                with open(latest_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                return jsonify(data)
            else:
                return jsonify({"error": "Benchmark data not found"}), 404
        
        @app.route('/api/alerts', methods=['GET'])
        def get_alerts():
            """Get alerts data."""
            alerts_dir = self.data_dir / "alerts"
            
            # Find latest alerts file
            alerts_files = list(alerts_dir.glob("alerts_data_*.json"))
            if alerts_files:
                latest_file = max(alerts_files, key=lambda p: p.stat().st_mtime)
                with open(latest_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                return jsonify(data)
            else:
                return jsonify({"alerts": [], "total_alerts": 0})
        
        @app.route('/api/reports', methods=['GET'])
        def get_reports():
            """Get list of available reports."""
            reports = []
            
            # Scan for markdown reports
            report_dirs = [
                self.data_dir / "custom_reports",
                self.data_dir / "data_storytelling",
                self.data_dir / "benchmarking",
                self.data_dir / "strategic_recommendations"
            ]
            
            for report_dir in report_dirs:
                if report_dir.exists():
                    for md_file in report_dir.rglob("*.md"):
                        reports.append({
                            "name": md_file.stem,
                            "path": str(md_file.relative_to(self.data_dir)),
                            "type": report_dir.name,
                            "modified": datetime.fromtimestamp(md_file.stat().st_mtime).isoformat()
                        })
            
            return jsonify({"reports": reports})
        
        @app.route('/api/reports/<path:report_path>', methods=['GET'])
        def get_report(report_path):
            """Get a specific report."""
            report_file = self.data_dir / report_path
            
            if report_file.exists() and report_file.suffix == ".md":
                with open(report_file, "r", encoding="utf-8") as f:
                    content = f.read()
                return jsonify({
                    "content": content,
                    "path": report_path
                })
            else:
                return jsonify({"error": "Report not found"}), 404
        
        @app.route('/api/statistics', methods=['GET'])
        def get_statistics():
            """Get overall statistics."""
            stats = {
                "total_phases": 0,
                "total_datasets": 0,
                "successful_predictions": 0,
                "models_used": set(),
                "phases": []
            }
            
            for phase_dir in ["phase_1_mvp", "phase_2_expansion", "phase_3_complete"]:
                result_file = self.data_dir / phase_dir / "reports" / f"{phase_dir}_results.json"
                if not result_file.exists():
                    result_file = self.data_dir / phase_dir / "reports" / f"{phase_dir}_enhanced_results.json"
                
                if result_file.exists():
                    with open(result_file, "r", encoding="utf-8") as f:
                        phase_data = json.load(f)
                    
                    stats["total_phases"] += 1
                    datasets = phase_data.get("datasets", {})
                    
                    if isinstance(datasets, dict):
                        stats["total_datasets"] += len(datasets)
                        
                        phase_stats = {
                            "phase": phase_dir,
                            "datasets": len(datasets),
                            "successful": 0
                        }
                        
                        for ds_name, ds_data in datasets.items():
                            if ds_data.get("status") == "SUCCESS":
                                stats["successful_predictions"] += 1
                                phase_stats["successful"] += 1
                            
                            # Track models
                            if "arima_metrics" in ds_data:
                                stats["models_used"].add("ARIMA")
                            if "prophet_metrics" in ds_data:
                                stats["models_used"].add("Prophet")
                        
                        stats["phases"].append(phase_stats)
            
            stats["models_used"] = list(stats["models_used"])
            return jsonify(stats)
    
    def run(self, host='0.0.0.0', port=5000, debug=False):
        """Run the API server."""
        print(f"\n{'='*80}")
        print(f"🚀 ML MARKET INTELLIGENCE API SERVER")
        print(f"{'='*80}")
        print(f"Starting server on http://{host}:{port}")
        print(f"API Documentation: http://{host}:{port}/api/health")
        print(f"{'='*80}\n")
        
        app.run(host=host, port=port, debug=debug)


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='ML Market Intelligence API Server')
    parser.add_argument('--host', type=str, default='0.0.0.0', help='Host to bind to')
    parser.add_argument('--port', type=int, default=5000, help='Port to bind to')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    
    args = parser.parse_args()
    
    server = APIServer()
    server.run(host=args.host, port=args.port, debug=args.debug)






































