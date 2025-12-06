"""
Advanced Features for Tower Location System
Performance optimizations, advanced analytics, and production enhancements
"""

import logging
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class AdvancedAnalytics:
    """Advanced analytics and insights for tower data"""
    
    def __init__(self, towers_df: pd.DataFrame):
        self.df = towers_df.copy()
    
    def calculate_coverage_metrics(self) -> Dict:
        """Calculate comprehensive coverage metrics"""
        metrics = {
            'total_towers': len(self.df),
            'unique_locations': len(self.df[['latitude', 'longitude']].drop_duplicates()),
            'states_covered': self.df['state_code'].nunique() if 'state_code' in self.df.columns else 0,
            'regions_covered': self.df['region'].nunique() if 'region' in self.df.columns else 0,
            'zones_covered': self.df['maintenance_zone'].nunique() if 'maintenance_zone' in self.df.columns else 0,
        }
        
        # Coverage density
        if 'latitude' in self.df.columns and 'longitude' in self.df.columns:
            valid_coords = self.df[self.df['latitude'].notna() & self.df['longitude'].notna()]
            if not valid_coords.empty:
                lat_range = valid_coords['latitude'].max() - valid_coords['latitude'].min()
                lon_range = valid_coords['longitude'].max() - valid_coords['longitude'].min()
                area_approx = lat_range * 111.0 * lon_range * 111.0 * np.cos(np.radians(valid_coords['latitude'].mean()))
                metrics['coverage_area_km2'] = area_approx
                metrics['tower_density_per_km2'] = len(valid_coords) / area_approx if area_approx > 0 else 0
        
        return metrics
    
    def identify_hotspots(self, top_n: int = 10) -> pd.DataFrame:
        """Identify tower density hotspots"""
        if 'maintenance_zone' in self.df.columns:
            hotspots = self.df.groupby('maintenance_zone').agg({
                'tower_id': 'count',
                'latitude': 'mean',
                'longitude': 'mean',
            }).reset_index()
            hotspots.columns = ['zone', 'tower_count', 'avg_lat', 'avg_lon']
            hotspots = hotspots.sort_values('tower_count', ascending=False).head(top_n)
            return hotspots
        return pd.DataFrame()
    
    def calculate_maintenance_priority(self) -> pd.DataFrame:
        """Calculate maintenance priority scores"""
        df = self.df.copy()
        
        # Priority factors
        priority_score = 0
        
        # Status factor
        if 'status' in df.columns:
            status_weights = {'inactive': 10, 'maintenance': 5, 'active': 1}
            df['status_priority'] = df['status'].map(status_weights).fillna(1)
            priority_score += df['status_priority']
        
        # Priority field factor
        if 'priority' in df.columns:
            priority_weights = {'High': 10, 'Medium': 5, 'Low': 1}
            df['priority_weight'] = df['priority'].map(priority_weights).fillna(1)
            priority_score += df['priority_weight']
        
        # Uptime factor (lower uptime = higher priority)
        if 'uptime_percent' in df.columns:
            df['uptime_priority'] = (100 - df['uptime_percent'].fillna(99)).clip(0, 20)
            priority_score += df['uptime_priority']
        
        df['maintenance_priority_score'] = priority_score
        df['maintenance_priority'] = pd.cut(
            df['maintenance_priority_score'],
            bins=[0, 5, 15, 100],
            labels=['Low', 'Medium', 'High']
        )
        
        return df.sort_values('maintenance_priority_score', ascending=False)
    
    def generate_insights_report(self) -> Dict:
        """Generate comprehensive insights report"""
        insights = {
            'generation_date': datetime.now().isoformat(),
            'coverage_metrics': self.calculate_coverage_metrics(),
            'hotspots': self.identify_hotspots().to_dict('records') if not self.identify_hotspots().empty else [],
            'status_distribution': self.df['status'].value_counts().to_dict() if 'status' in self.df.columns else {},
            'priority_distribution': self.df['priority'].value_counts().to_dict() if 'priority' in self.df.columns else {},
            'regional_breakdown': self.df.groupby('region').size().to_dict() if 'region' in self.df.columns else {},
        }
        
        return insights


class PerformanceOptimizer:
    """Performance optimizations for large datasets"""
    
    @staticmethod
    def optimize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
        """Optimize DataFrame memory usage"""
        df = df.copy()
        
        # Optimize numeric columns
        for col in df.select_dtypes(include=['int64']).columns:
            df[col] = pd.to_numeric(df[col], downcast='integer')
        
        for col in df.select_dtypes(include=['float64']).columns:
            df[col] = pd.to_numeric(df[col], downcast='float')
        
        # Optimize string columns
        for col in df.select_dtypes(include=['object']).columns:
            num_unique_values = len(df[col].unique())
            num_total_values = len(df[col])
            if num_unique_values / num_total_values < 0.5:
                df[col] = df[col].astype('category')
        
        return df
    
    @staticmethod
    def batch_process(df: pd.DataFrame, batch_size: int = 1000, func=None):
        """Process DataFrame in batches"""
        results = []
        total_batches = len(df) // batch_size + (1 if len(df) % batch_size > 0 else 0)
        
        for i in range(0, len(df), batch_size):
            batch = df.iloc[i:i+batch_size]
            if func:
                result = func(batch)
                results.append(result)
            logger.info(f"Processed batch {i//batch_size + 1}/{total_batches}")
        
        return results


class DataQualityEnhancer:
    """Enhanced data quality checks and improvements"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.quality_issues = []
    
    def detect_quality_issues(self) -> List[Dict]:
        """Detect and catalog data quality issues"""
        issues = []
        
        # Missing coordinates
        if 'latitude' in self.df.columns and 'longitude' in self.df.columns:
            missing_coords = self.df[self.df['latitude'].isna() | self.df['longitude'].isna()]
            if not missing_coords.empty:
                issues.append({
                    'type': 'missing_coordinates',
                    'count': len(missing_coords),
                    'severity': 'high',
                    'description': f"{len(missing_coords)} towers missing coordinates"
                })
        
        # Out of bounds coordinates
        if 'latitude' in self.df.columns and 'longitude' in self.df.columns:
            brazil_bounds = {
                'min_lat': -33.75, 'max_lat': 5.27,
                'min_lon': -73.99, 'max_lon': -28.84
            }
            out_of_bounds = self.df[
                (self.df['latitude'] < brazil_bounds['min_lat']) |
                (self.df['latitude'] > brazil_bounds['max_lat']) |
                (self.df['longitude'] < brazil_bounds['min_lon']) |
                (self.df['longitude'] > brazil_bounds['max_lon'])
            ]
            if not out_of_bounds.empty:
                issues.append({
                    'type': 'out_of_bounds',
                    'count': len(out_of_bounds),
                    'severity': 'high',
                    'description': f"{len(out_of_bounds)} towers outside Brazil bounds"
                })
        
        # Missing required fields
        required_fields = ['tower_id', 'latitude', 'longitude']
        for field in required_fields:
            if field in self.df.columns:
                missing = self.df[field].isna().sum()
                if missing > 0:
                    issues.append({
                        'type': f'missing_{field}',
                        'count': int(missing),
                        'severity': 'medium',
                        'description': f"{missing} towers missing {field}"
                    })
        
        self.quality_issues = issues
        return issues
    
    def fix_quality_issues(self) -> pd.DataFrame:
        """Attempt to fix detected quality issues"""
        df = self.df.copy()
        
        # Remove towers with missing critical data
        if 'latitude' in df.columns and 'longitude' in df.columns:
            df = df[df['latitude'].notna() & df['longitude'].notna()]
        
        # Remove out of bounds coordinates
        brazil_bounds = {
            'min_lat': -33.75, 'max_lat': 5.27,
            'min_lon': -73.99, 'max_lon': -28.84
        }
        df = df[
            (df['latitude'] >= brazil_bounds['min_lat']) &
            (df['latitude'] <= brazil_bounds['max_lat']) &
            (df['longitude'] >= brazil_bounds['min_lon']) &
            (df['longitude'] <= brazil_bounds['max_lon'])
        ]
        
        return df
    
    def generate_quality_report(self) -> Dict:
        """Generate data quality report"""
        issues = self.detect_quality_issues()
        
        return {
            'total_towers': len(self.df),
            'quality_issues_found': len(issues),
            'issues': issues,
            'quality_score': max(0, 100 - len(issues) * 10),
            'recommendations': self._generate_recommendations(issues)
        }
    
    def _generate_recommendations(self, issues: List[Dict]) -> List[str]:
        """Generate recommendations based on quality issues"""
        recommendations = []
        
        for issue in issues:
            if issue['type'] == 'missing_coordinates':
                recommendations.append("Add coordinate data from ANATEL or manual research")
            elif issue['type'] == 'out_of_bounds':
                recommendations.append("Verify and correct coordinate data")
            elif 'missing_' in issue['type']:
                recommendations.append(f"Fill missing {issue['type'].replace('missing_', '')} data")
        
        return recommendations


class ExportManager:
    """Advanced export and format management"""
    
    def __init__(self, df: pd.DataFrame, output_dir: Path):
        self.df = df
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def export_all_formats(self, base_name: str = "tower_inventory") -> Dict[str, Path]:
        """Export to all supported formats"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        exports = {}
        
        # CSV
        csv_path = self.output_dir / f"{base_name}_{timestamp}.csv"
        self.df.to_csv(csv_path, index=False, encoding='utf-8')
        exports['csv'] = csv_path
        
        # JSON
        json_path = self.output_dir / f"{base_name}_{timestamp}.json"
        self.df.to_json(json_path, orient='records', indent=2, date_format='iso')
        exports['json'] = json_path
        
        # Parquet (efficient for large datasets)
        try:
            parquet_path = self.output_dir / f"{base_name}_{timestamp}.parquet"
            self.df.to_parquet(parquet_path, compression='snappy', index=False)
            exports['parquet'] = parquet_path
        except Exception as e:
            logger.warning(f"Parquet export failed: {str(e)}")
        
        # Excel (if openpyxl available)
        try:
            excel_path = self.output_dir / f"{base_name}_{timestamp}.xlsx"
            self.df.to_excel(excel_path, index=False, engine='openpyxl')
            exports['excel'] = excel_path
        except Exception as e:
            logger.warning(f"Excel export failed: {str(e)}")
        
        return exports


def apply_advanced_features(towers_df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
    """
    Apply all advanced features to tower data
    
    Returns:
        Tuple of (enhanced_dataframe, analytics_report)
    """
    logger.info("Applying advanced features...")
    
    # Optimize performance
    optimizer = PerformanceOptimizer()
    optimized_df = optimizer.optimize_dataframe(towers_df)
    logger.info("✓ Performance optimization complete")
    
    # Enhance data quality
    quality_enhancer = DataQualityEnhancer(optimized_df)
    quality_report = quality_enhancer.generate_quality_report()
    fixed_df = quality_enhancer.fix_quality_issues()
    logger.info(f"✓ Data quality enhancement complete (score: {quality_report['quality_score']})")
    
    # Advanced analytics
    analytics = AdvancedAnalytics(fixed_df)
    insights = analytics.generate_insights_report()
    prioritized_df = analytics.calculate_maintenance_priority()
    logger.info("✓ Advanced analytics complete")
    
    # Combine reports
    comprehensive_report = {
        'quality': quality_report,
        'insights': insights,
        'generation_date': datetime.now().isoformat(),
    }
    
    return prioritized_df, comprehensive_report

