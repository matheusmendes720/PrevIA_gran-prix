"""
Real-time Monitoring Dashboard for Tower Location System
Tracks execution, performance, and data quality metrics
"""

import logging
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
import pandas as pd

logger = logging.getLogger(__name__)


class SystemMonitor:
    """Monitor system execution and performance"""
    
    def __init__(self, log_dir: Path):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.metrics_file = self.log_dir / "system_metrics.json"
        self.metrics = self._load_metrics()
    
    def _load_metrics(self) -> Dict:
        """Load existing metrics"""
        if self.metrics_file.exists():
            try:
                with open(self.metrics_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return {
            'executions': [],
            'total_executions': 0,
            'total_towers_processed': 0,
            'average_execution_time': 0,
            'success_rate': 0,
        }
    
    def record_execution(self, execution_data: Dict):
        """Record execution metrics"""
        execution = {
            'timestamp': datetime.now().isoformat(),
            'duration_seconds': execution_data.get('duration', 0),
            'towers_processed': execution_data.get('towers_processed', 0),
            'success': execution_data.get('success', False),
            'steps_completed': execution_data.get('steps_completed', []),
            'errors': execution_data.get('errors', []),
        }
        
        self.metrics['executions'].append(execution)
        self.metrics['total_executions'] = len(self.metrics['executions'])
        self.metrics['total_towers_processed'] += execution['towers_processed']
        
        # Calculate averages
        if self.metrics['executions']:
            durations = [e['duration_seconds'] for e in self.metrics['executions']]
            self.metrics['average_execution_time'] = sum(durations) / len(durations)
            
            successes = sum(1 for e in self.metrics['executions'] if e['success'])
            self.metrics['success_rate'] = (successes / len(self.metrics['executions'])) * 100
        
        self._save_metrics()
    
    def _save_metrics(self):
        """Save metrics to file"""
        try:
            with open(self.metrics_file, 'w') as f:
                json.dump(self.metrics, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Failed to save metrics: {str(e)}")
    
    def get_dashboard_data(self) -> Dict:
        """Get current dashboard data"""
        recent_executions = self.metrics['executions'][-10:]  # Last 10
        
        return {
            'summary': {
                'total_executions': self.metrics['total_executions'],
                'total_towers_processed': self.metrics['total_towers_processed'],
                'average_execution_time': round(self.metrics['average_execution_time'], 2),
                'success_rate': round(self.metrics['success_rate'], 2),
            },
            'recent_executions': recent_executions,
            'last_updated': datetime.now().isoformat(),
        }
    
    def generate_dashboard_html(self) -> str:
        """Generate HTML dashboard"""
        dashboard_data = self.get_dashboard_data()
        
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Tower Location System Dashboard</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .dashboard {{ max-width: 1200px; margin: 0 auto; }}
        .card {{ background: white; padding: 20px; margin: 10px 0; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .metric {{ display: inline-block; margin: 10px 20px; text-align: center; }}
        .metric-value {{ font-size: 32px; font-weight: bold; color: #2196F3; }}
        .metric-label {{ font-size: 14px; color: #666; }}
        .success {{ color: #4CAF50; }}
        .error {{ color: #F44336; }}
        table {{ width: 100%; border-collapse: collapse; }}
        th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }}
        th {{ background: #f0f0f0; }}
    </style>
</head>
<body>
    <div class="dashboard">
        <h1>🏗️ Tower Location System Dashboard</h1>
        
        <div class="card">
            <h2>System Summary</h2>
            <div class="metric">
                <div class="metric-value">{dashboard_data['summary']['total_executions']}</div>
                <div class="metric-label">Total Executions</div>
            </div>
            <div class="metric">
                <div class="metric-value">{dashboard_data['summary']['total_towers_processed']:,}</div>
                <div class="metric-label">Towers Processed</div>
            </div>
            <div class="metric">
                <div class="metric-value">{dashboard_data['summary']['average_execution_time']}s</div>
                <div class="metric-label">Avg Execution Time</div>
            </div>
            <div class="metric">
                <div class="metric-value {'success' if dashboard_data['summary']['success_rate'] > 90 else 'error'}">
                    {dashboard_data['summary']['success_rate']}%
                </div>
                <div class="metric-label">Success Rate</div>
            </div>
        </div>
        
        <div class="card">
            <h2>Recent Executions</h2>
            <table>
                <tr>
                    <th>Timestamp</th>
                    <th>Duration</th>
                    <th>Towers</th>
                    <th>Status</th>
                </tr>
        """
        
        for exec in dashboard_data['recent_executions']:
            status_class = 'success' if exec['success'] else 'error'
            status_text = '✓ Success' if exec['success'] else '✗ Failed'
            html += f"""
                <tr>
                    <td>{exec['timestamp'][:19]}</td>
                    <td>{exec['duration_seconds']:.1f}s</td>
                    <td>{exec['towers_processed']:,}</td>
                    <td class="{status_class}">{status_text}</td>
                </tr>
            """
        
        html += """
            </table>
        </div>
        
        <div class="card">
            <p><small>Last updated: {}</small></p>
        </div>
    </div>
</body>
</html>
        """.format(dashboard_data['last_updated'])
        
        return html

