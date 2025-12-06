"""
Data Health Monitoring
Continuous monitoring of data quality and system health
"""

import logging
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List
import json

logger = logging.getLogger(__name__)


class DataHealthMonitor:
    """Monitor data health over time"""
    
    def __init__(self, data_dir: Path):
        self.data_dir = Path(data_dir)
        self.health_history_file = self.data_dir / "health_history.json"
        self.health_history = self._load_history()
    
    def _load_history(self) -> List[Dict]:
        """Load health history"""
        if self.health_history_file.exists():
            try:
                with open(self.health_history_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return []
    
    def check_data_health(self, towers_df: pd.DataFrame) -> Dict:
        """Check current data health"""
        health = {
            'timestamp': datetime.now().isoformat(),
            'total_towers': len(towers_df),
            'metrics': {}
        }
        
        # Coordinate health
        if 'latitude' in towers_df.columns and 'longitude' in towers_df.columns:
            valid_coords = towers_df[towers_df['latitude'].notna() & towers_df['longitude'].notna()]
            health['metrics']['coordinate_completeness'] = {
                'valid': len(valid_coords),
                'total': len(towers_df),
                'percentage': round(len(valid_coords) / len(towers_df) * 100, 2) if len(towers_df) > 0 else 0
            }
        
        # Required fields health
        required_fields = ['tower_id', 'latitude', 'longitude']
        for field in required_fields:
            if field in towers_df.columns:
                completeness = towers_df[field].notna().sum() / len(towers_df) * 100 if len(towers_df) > 0 else 0
                health['metrics'][f'{field}_completeness'] = round(completeness, 2)
        
        # Status distribution
        if 'status' in towers_df.columns:
            health['metrics']['status_distribution'] = towers_df['status'].value_counts().to_dict()
        
        # Calculate overall health score
        health['overall_score'] = self._calculate_health_score(health['metrics'])
        health['status'] = 'healthy' if health['overall_score'] >= 90 else 'degraded' if health['overall_score'] >= 70 else 'unhealthy'
        
        return health
    
    def _calculate_health_score(self, metrics: Dict) -> float:
        """Calculate overall health score"""
        scores = []
        
        # Coordinate completeness (40% weight)
        if 'coordinate_completeness' in metrics:
            scores.append(metrics['coordinate_completeness']['percentage'] * 0.4)
        
        # Required fields (30% weight)
        field_scores = []
        for key in metrics:
            if '_completeness' in key and key != 'coordinate_completeness':
                field_scores.append(metrics[key])
        if field_scores:
            avg_field_score = sum(field_scores) / len(field_scores)
            scores.append(avg_field_score * 0.3)
        
        # Status distribution (30% weight)
        if 'status_distribution' in metrics:
            # Prefer more 'active' status
            status_dist = metrics['status_distribution']
            total = sum(status_dist.values())
            if total > 0:
                active_pct = (status_dist.get('active', 0) / total) * 100
                scores.append(active_pct * 0.3)
        
        return round(sum(scores), 2) if scores else 0.0
    
    def record_health_check(self, health: Dict):
        """Record health check in history"""
        self.health_history.append(health)
        
        # Keep only last 100 records
        if len(self.health_history) > 100:
            self.health_history = self.health_history[-100:]
        
        self._save_history()
    
    def _save_history(self):
        """Save health history"""
        try:
            with open(self.health_history_file, 'w') as f:
                json.dump(self.health_history, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Failed to save health history: {str(e)}")
    
    def get_health_trends(self, days: int = 7) -> Dict:
        """Get health trends over time"""
        cutoff_date = datetime.now() - timedelta(days=days)
        
        recent_checks = [
            h for h in self.health_history
            if datetime.fromisoformat(h['timestamp']) >= cutoff_date
        ]
        
        if not recent_checks:
            return {'trend': 'no_data', 'checks': 0}
        
        scores = [h['overall_score'] for h in recent_checks]
        
        trend = 'stable'
        if len(scores) >= 2:
            if scores[-1] > scores[0] + 5:
                trend = 'improving'
            elif scores[-1] < scores[0] - 5:
                trend = 'degrading'
        
        return {
            'trend': trend,
            'checks': len(recent_checks),
            'average_score': round(sum(scores) / len(scores), 2),
            'current_score': scores[-1] if scores else 0,
            'min_score': min(scores) if scores else 0,
            'max_score': max(scores) if scores else 0,
        }
    
    def generate_health_report(self, towers_df: pd.DataFrame) -> Dict:
        """Generate comprehensive health report"""
        current_health = self.check_data_health(towers_df)
        self.record_health_check(current_health)
        
        trends = self.get_health_trends(days=7)
        
        report = {
            'current_health': current_health,
            'trends': trends,
            'recommendations': self._generate_recommendations(current_health, trends),
            'generated_at': datetime.now().isoformat()
        }
        
        return report
    
    def _generate_recommendations(self, health: Dict, trends: Dict) -> List[str]:
        """Generate health recommendations"""
        recommendations = []
        
        if health['overall_score'] < 90:
            recommendations.append("Data quality below optimal - review data sources")
        
        if health['metrics'].get('coordinate_completeness', {}).get('percentage', 100) < 95:
            recommendations.append("Coordinate completeness low - verify data extraction")
        
        if trends['trend'] == 'degrading':
            recommendations.append("Data health trending down - investigate recent changes")
        
        if not recommendations:
            recommendations.append("Data health is optimal - no action needed")
        
        return recommendations

