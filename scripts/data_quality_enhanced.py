"""
Enhanced Data Quality Module
Advanced quality checks, fixes, and reporting
"""

import logging
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)


class EnhancedDataQuality:
    """Enhanced data quality checks and fixes"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.quality_issues = []
        self.fixes_applied = []
    
    def comprehensive_quality_check(self) -> Dict:
        """Comprehensive quality check"""
        logger.info("Running comprehensive quality check...")
        
        checks = {
            'coordinate_validation': self._check_coordinates(),
            'duplicate_detection': self._check_duplicates(),
            'required_fields': self._check_required_fields(),
            'data_types': self._check_data_types(),
            'value_ranges': self._check_value_ranges(),
            'consistency': self._check_consistency(),
            'completeness': self._check_completeness(),
        }
        
        # Calculate overall score
        scores = [check.get('score', 0) for check in checks.values() if isinstance(check, dict)]
        overall_score = sum(scores) / len(scores) if scores else 0
        
        return {
            'overall_score': round(overall_score, 2),
            'checks': checks,
            'total_issues': sum(len(check.get('issues', [])) for check in checks.values() if isinstance(check, dict)),
            'timestamp': datetime.now().isoformat()
        }
    
    def _check_coordinates(self) -> Dict:
        """Check coordinate quality"""
        issues = []
        
        if 'latitude' in self.df.columns and 'longitude' in self.df.columns:
            # Missing coordinates
            missing = self.df[self.df['latitude'].isna() | self.df['longitude'].isna()]
            if not missing.empty:
                issues.append({
                    'type': 'missing_coordinates',
                    'count': len(missing),
                    'severity': 'high'
                })
            
            # Out of bounds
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
                    'severity': 'high'
                })
            
            # Invalid coordinates (0,0 or similar)
            invalid = self.df[
                (self.df['latitude'] == 0) & (self.df['longitude'] == 0)
            ]
            if not invalid.empty:
                issues.append({
                    'type': 'invalid_coordinates',
                    'count': len(invalid),
                    'severity': 'medium'
                })
        
        score = 100 - (len(issues) * 20) if issues else 100
        return {'score': max(0, score), 'issues': issues}
    
    def _check_duplicates(self) -> Dict:
        """Check for duplicates"""
        issues = []
        
        # Exact duplicates
        exact_dupes = self.df.duplicated(subset=['tower_id'] if 'tower_id' in self.df.columns else [])
        if exact_dupes.any():
            issues.append({
                'type': 'exact_duplicates',
                'count': exact_dupes.sum(),
                'severity': 'high'
            })
        
        # Coordinate duplicates (within 10m)
        if 'latitude' in self.df.columns and 'longitude' in self.df.columns:
            # Simplified check - exact coordinate matches
            coord_dupes = self.df.duplicated(subset=['latitude', 'longitude'])
            if coord_dupes.any():
                issues.append({
                    'type': 'coordinate_duplicates',
                    'count': coord_dupes.sum(),
                    'severity': 'medium'
                })
        
        score = 100 - (len(issues) * 15) if issues else 100
        return {'score': max(0, score), 'issues': issues}
    
    def _check_required_fields(self) -> Dict:
        """Check required fields"""
        required = ['tower_id', 'latitude', 'longitude']
        issues = []
        
        for field in required:
            if field in self.df.columns:
                missing = self.df[field].isna().sum()
                if missing > 0:
                    issues.append({
                        'type': f'missing_{field}',
                        'count': int(missing),
                        'severity': 'high' if field in ['tower_id', 'latitude', 'longitude'] else 'medium'
                    })
        
        score = 100 - (len(issues) * 25) if issues else 100
        return {'score': max(0, score), 'issues': issues}
    
    def _check_data_types(self) -> Dict:
        """Check data types"""
        issues = []
        
        # Check numeric fields
        numeric_fields = ['latitude', 'longitude', 'height_meters', 'uptime_percent']
        for field in numeric_fields:
            if field in self.df.columns:
                if not pd.api.types.is_numeric_dtype(self.df[field]):
                    issues.append({
                        'type': f'invalid_type_{field}',
                        'expected': 'numeric',
                        'actual': str(self.df[field].dtype),
                        'severity': 'medium'
                    })
        
        score = 100 - (len(issues) * 10) if issues else 100
        return {'score': max(0, score), 'issues': issues}
    
    def _check_value_ranges(self) -> Dict:
        """Check value ranges"""
        issues = []
        
        # Check latitude range
        if 'latitude' in self.df.columns:
            invalid_lat = self.df[
                (self.df['latitude'] < -90) | (self.df['latitude'] > 90)
            ]
            if not invalid_lat.empty:
                issues.append({
                    'type': 'invalid_latitude_range',
                    'count': len(invalid_lat),
                    'severity': 'high'
                })
        
        # Check longitude range
        if 'longitude' in self.df.columns:
            invalid_lon = self.df[
                (self.df['longitude'] < -180) | (self.df['longitude'] > 180)
            ]
            if not invalid_lon.empty:
                issues.append({
                    'type': 'invalid_longitude_range',
                    'count': len(invalid_lon),
                    'severity': 'high'
                })
        
        score = 100 - (len(issues) * 20) if issues else 100
        return {'score': max(0, score), 'issues': issues}
    
    def _check_consistency(self) -> Dict:
        """Check data consistency"""
        issues = []
        
        # Check region-state consistency
        if 'region' in self.df.columns and 'state_code' in self.df.columns:
            # This would require a mapping - simplified for now
            pass
        
        score = 100 - (len(issues) * 10) if issues else 100
        return {'score': max(0, score), 'issues': issues}
    
    def _check_completeness(self) -> Dict:
        """Check data completeness"""
        issues = []
        
        # Overall completeness
        total_cells = len(self.df) * len(self.df.columns)
        missing_cells = self.df.isna().sum().sum()
        completeness_pct = (1 - missing_cells / total_cells) * 100 if total_cells > 0 else 100
        
        if completeness_pct < 95:
            issues.append({
                'type': 'low_completeness',
                'completeness_percentage': round(completeness_pct, 2),
                'severity': 'medium'
            })
        
        score = completeness_pct
        return {'score': round(score, 2), 'issues': issues, 'completeness_percentage': round(completeness_pct, 2)}
    
    def apply_quality_fixes(self) -> pd.DataFrame:
        """Apply automatic quality fixes"""
        logger.info("Applying quality fixes...")
        
        df = self.df.copy()
        fixes = []
        
        # Fix 1: Remove invalid coordinates
        if 'latitude' in df.columns and 'longitude' in df.columns:
            initial_count = len(df)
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
            removed = initial_count - len(df)
            if removed > 0:
                fixes.append(f"Removed {removed} towers with out-of-bounds coordinates")
        
        # Fix 2: Remove exact duplicates
        if 'tower_id' in df.columns:
            initial_count = len(df)
            df = df.drop_duplicates(subset=['tower_id'], keep='first')
            removed = initial_count - len(df)
            if removed > 0:
                fixes.append(f"Removed {removed} duplicate towers")
        
        # Fix 3: Remove rows with missing critical fields
        critical_fields = ['tower_id', 'latitude', 'longitude']
        if all(field in df.columns for field in critical_fields):
            initial_count = len(df)
            df = df.dropna(subset=critical_fields)
            removed = initial_count - len(df)
            if removed > 0:
                fixes.append(f"Removed {removed} towers with missing critical fields")
        
        self.fixes_applied = fixes
        logger.info(f"✓ Applied {len(fixes)} quality fixes")
        
        return df

