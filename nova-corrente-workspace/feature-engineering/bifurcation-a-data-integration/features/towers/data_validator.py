"""
Data Validator
Validates tower location data quality and completeness
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple

# Optional geopy import
try:
    from geopy.distance import geodesic
except ImportError:
    # Fallback distance calculation
    def geodesic(point1, point2):
        lat1, lon1 = point1
        lat2, lon2 = point2
        R = 6371
        dlat = np.radians(lat2 - lat1)
        dlon = np.radians(lon2 - lon1)
        a = np.sin(dlat/2)**2 + np.cos(np.radians(lat1)) * np.cos(np.radians(lat2)) * np.sin(dlon/2)**2
        c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1-a))
        distance_km = R * c
        class Distance:
            def __init__(self, km):
                self.kilometers = km
                self.meters = km * 1000
        return Distance(distance_km)

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Brazilian coordinate bounds
BRAZIL_BOUNDS = {
    'min_lat': -33.75,
    'max_lat': 5.27,
    'min_lon': -73.99,
    'max_lon': -28.84
}


class DataValidator:
    """Validate tower location data quality"""
    
    def __init__(self):
        self.validation_results = {}
    
    def validate_coordinates(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Validate coordinate bounds and format
        
        Args:
            df: DataFrame with 'latitude' and 'longitude' columns
            
        Returns:
            DataFrame with validation flags
        """
        logger.info("Validating coordinates...")
        
        df = df.copy()
        
        # Add validation columns
        df['lat_valid'] = False
        df['lon_valid'] = False
        df['coords_valid'] = False
        df['in_brazil_bounds'] = False
        
        # Validate latitude
        if 'latitude' in df.columns:
            df['lat_valid'] = (
                df['latitude'].notna() &
                (df['latitude'] >= BRAZIL_BOUNDS['min_lat']) &
                (df['latitude'] <= BRAZIL_BOUNDS['max_lat'])
            )
        
        # Validate longitude
        if 'longitude' in df.columns:
            df['lon_valid'] = (
                df['longitude'].notna() &
                (df['longitude'] >= BRAZIL_BOUNDS['min_lon']) &
                (df['longitude'] <= BRAZIL_BOUNDS['max_lon'])
            )
        
        # Both coordinates valid
        df['coords_valid'] = df['lat_valid'] & df['lon_valid']
        
        # In Brazil bounds
        df['in_brazil_bounds'] = df['coords_valid']
        
        invalid_count = (~df['coords_valid']).sum()
        logger.info(f"✓ Validated coordinates: {invalid_count} invalid out of {len(df)}")
        
        return df
    
    def detect_duplicates(self, df: pd.DataFrame, threshold_m: float = 10) -> pd.DataFrame:
        """
        Detect duplicate towers based on coordinate proximity
        
        Args:
            df: DataFrame with 'latitude' and 'longitude' columns
            threshold_m: Distance threshold in meters for considering duplicates
            
        Returns:
            DataFrame with duplicate flags
        """
        logger.info(f"Detecting duplicates (threshold: {threshold_m}m)...")
        
        df = df.copy()
        df['is_duplicate'] = False
        df['duplicate_group'] = None
        
        if df.empty or 'latitude' not in df.columns or 'longitude' not in df.columns:
            return df
        
        # Filter valid coordinates
        valid_df = df[df['latitude'].notna() & df['longitude'].notna()].copy()
        
        if valid_df.empty:
            return df
        
        threshold_km = threshold_m / 1000.0
        duplicate_groups = []
        group_id = 0
        
        # Check each tower against others
        for i, tower1 in valid_df.iterrows():
            if df.at[i, 'is_duplicate']:
                continue
            
            group = [i]
            
            for j, tower2 in valid_df.iterrows():
                if i >= j or df.at[j, 'is_duplicate']:
                    continue
                
                distance_km = geodesic(
                    (tower1['latitude'], tower1['longitude']),
                    (tower2['latitude'], tower2['longitude'])
                ).kilometers
                
                if distance_km <= threshold_km:
                    group.append(j)
                    df.at[j, 'is_duplicate'] = True
                    df.at[j, 'duplicate_group'] = group_id
            
            if len(group) > 1:
                df.at[i, 'is_duplicate'] = True
                df.at[i, 'duplicate_group'] = group_id
                duplicate_groups.append(group)
                group_id += 1
        
        duplicate_count = df['is_duplicate'].sum()
        logger.info(f"✓ Detected {duplicate_count} duplicate towers in {len(duplicate_groups)} groups")
        
        return df
    
    def validate_required_fields(self, df: pd.DataFrame, required_fields: Optional[List[str]] = None) -> Dict:
        """
        Validate required fields are present and non-null
        
        Args:
            df: DataFrame to validate
            required_fields: List of required field names (default: common tower fields)
            
        Returns:
            Dictionary with validation results
        """
        logger.info("Validating required fields...")
        
        if required_fields is None:
            required_fields = ['tower_id', 'latitude', 'longitude']
        
        results = {
            'total_records': len(df),
            'required_fields': required_fields,
            'field_completeness': {},
            'records_with_all_fields': 0,
        }
        
        # Check each required field
        for field in required_fields:
            if field in df.columns:
                non_null_count = df[field].notna().sum()
                completeness = (non_null_count / len(df) * 100) if len(df) > 0 else 0
                results['field_completeness'][field] = {
                    'non_null_count': int(non_null_count),
                    'null_count': int(len(df) - non_null_count),
                    'completeness_percent': round(completeness, 2)
                }
            else:
                results['field_completeness'][field] = {
                    'non_null_count': 0,
                    'null_count': len(df),
                    'completeness_percent': 0.0,
                    'field_missing': True
                }
        
        # Count records with all required fields
        all_fields_present = True
        for field in required_fields:
            if field not in df.columns or df[field].isna().any():
                all_fields_present = False
                break
        
        if all_fields_present:
            results['records_with_all_fields'] = len(df)
        else:
            # Count records where all required fields are non-null
            mask = pd.Series([True] * len(df))
            for field in required_fields:
                if field in df.columns:
                    mask = mask & df[field].notna()
                else:
                    mask = pd.Series([False] * len(df))
            
            results['records_with_all_fields'] = int(mask.sum())
        
        logger.info(f"✓ Field validation complete: {results['records_with_all_fields']}/{results['total_records']} records complete")
        
        return results
    
    def cross_validate_sources(self, sources: List[pd.DataFrame], 
                              source_names: Optional[List[str]] = None) -> Dict:
        """
        Cross-validate data consistency across multiple sources
        
        Args:
            sources: List of DataFrames from different sources
            source_names: Optional list of source names
            
        Returns:
            Dictionary with cross-validation results
        """
        logger.info(f"Cross-validating {len(sources)} data sources...")
        
        if source_names is None:
            source_names = [f"Source_{i+1}" for i in range(len(sources))]
        
        results = {
            'sources': source_names,
            'source_counts': {},
            'coordinate_ranges': {},
            'overlaps': {},
        }
        
        # Analyze each source
        for i, (df, name) in enumerate(zip(sources, source_names)):
            results['source_counts'][name] = len(df)
            
            if 'latitude' in df.columns and 'longitude' in df.columns:
                valid_coords = df[df['latitude'].notna() & df['longitude'].notna()]
                
                if not valid_coords.empty:
                    results['coordinate_ranges'][name] = {
                        'min_lat': float(valid_coords['latitude'].min()),
                        'max_lat': float(valid_coords['latitude'].max()),
                        'min_lon': float(valid_coords['longitude'].min()),
                        'max_lon': float(valid_coords['longitude'].max()),
                    }
        
        # Check overlaps between sources (if tower_id available)
        for i, (df1, name1) in enumerate(zip(sources, source_names)):
            for j, (df2, name2) in enumerate(zip(sources, source_names)):
                if i >= j:
                    continue
                
                if 'tower_id' in df1.columns and 'tower_id' in df2.columns:
                    overlap = len(set(df1['tower_id']) & set(df2['tower_id']))
                    results['overlaps'][f"{name1}_vs_{name2}"] = overlap
        
        logger.info("✓ Cross-validation complete")
        return results
    
    def validate_coverage_completeness(self, df: pd.DataFrame, expected_count: int = 18000) -> Dict:
        """
        Validate coverage completeness (total tower count)
        
        Args:
            df: DataFrame with tower data
            expected_count: Expected total number of towers
            
        Returns:
            Dictionary with completeness validation results
        """
        logger.info(f"Validating coverage completeness (expected: {expected_count})...")
        
        actual_count = len(df)
        difference = actual_count - expected_count
        percentage_match = (actual_count / expected_count * 100) if expected_count > 0 else 0
        
        # Tolerance: 5% difference
        tolerance = expected_count * 0.05
        is_valid = abs(difference) <= tolerance
        
        results = {
            'expected_count': expected_count,
            'actual_count': actual_count,
            'difference': difference,
            'percentage_match': round(percentage_match, 2),
            'tolerance': tolerance,
            'is_valid': is_valid,
            'status': 'VALID' if is_valid else 'INVALID',
        }
        
        # Add breakdown by region if available
        if 'region' in df.columns:
            results['towers_by_region'] = df['region'].value_counts().to_dict()
        
        # Add breakdown by state if available
        if 'state_code' in df.columns:
            results['towers_by_state'] = df['state_code'].value_counts().to_dict()
        
        logger.info(f"✓ Completeness validation: {actual_count}/{expected_count} towers ({percentage_match:.1f}%)")
        
        return results
    
    def validate_all(self, df: pd.DataFrame, expected_count: int = 18000) -> Dict:
        """
        Run all validation checks
        
        Args:
            df: DataFrame to validate
            expected_count: Expected total tower count
            
        Returns:
            Dictionary with all validation results
        """
        logger.info("=" * 80)
        logger.info("RUNNING ALL VALIDATION CHECKS")
        logger.info("=" * 80)
        
        results = {
            'coordinate_validation': {},
            'duplicate_detection': {},
            'required_fields': {},
            'coverage_completeness': {},
            'summary': {},
        }
        
        # Validate coordinates
        df_validated = self.validate_coordinates(df)
        results['coordinate_validation'] = {
            'valid_count': int(df_validated['coords_valid'].sum()),
            'invalid_count': int((~df_validated['coords_valid']).sum()),
            'valid_percentage': round((df_validated['coords_valid'].sum() / len(df) * 100), 2) if len(df) > 0 else 0
        }
        
        # Detect duplicates
        df_duplicates = self.detect_duplicates(df_validated[df_validated['coords_valid']])
        results['duplicate_detection'] = {
            'duplicate_count': int(df_duplicates['is_duplicate'].sum()),
            'unique_count': int((~df_duplicates['is_duplicate']).sum()),
        }
        
        # Validate required fields
        results['required_fields'] = self.validate_required_fields(df)
        
        # Validate coverage completeness
        results['coverage_completeness'] = self.validate_coverage_completeness(df, expected_count)
        
        # Summary
        results['summary'] = {
            'total_records': len(df),
            'valid_coordinates': results['coordinate_validation']['valid_count'],
            'duplicates': results['duplicate_detection']['duplicate_count'],
            'completeness_status': results['coverage_completeness']['status'],
            'overall_status': 'VALID' if (
                results['coordinate_validation']['valid_percentage'] > 95 and
                results['coverage_completeness']['is_valid']
            ) else 'NEEDS_REVIEW'
        }
        
        logger.info("=" * 80)
        logger.info("VALIDATION COMPLETE")
        logger.info("=" * 80)
        logger.info(f"Overall Status: {results['summary']['overall_status']}")
        
        return results


def main():
    """Example usage"""
    # Create sample data
    sample_towers = pd.DataFrame({
        'tower_id': [f'T{i:04d}' for i in range(100)],
        'latitude': np.random.uniform(-23.0, -24.0, 100),
        'longitude': np.random.uniform(-46.0, -47.0, 100),
        'region': ['Southeast'] * 100,
    })
    
    validator = DataValidator()
    results = validator.validate_all(sample_towers, expected_count=100)
    
    print("\nValidation Results:")
    print(f"Status: {results['summary']['overall_status']}")
    print(f"Valid Coordinates: {results['coordinate_validation']['valid_count']}")
    print(f"Duplicates: {results['duplicate_detection']['duplicate_count']}")


if __name__ == '__main__':
    main()

