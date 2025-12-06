"""
Data Processor Module
Handles data cleaning, validation, and organization by state/region
"""

import logging
import pandas as pd
import geopandas as gpd
from typing import Dict, List, Tuple, Optional
from pathlib import Path
from datetime import datetime
from config import config

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class DataProcessor:
    """Processes and organizes tower data by geographic region"""
    
    def __init__(self):
        self.config = config
        self.df = None
        self.validation_report = {}
    
    def process_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Main processing pipeline
        
        Args:
            df: Raw tower dataframe
        
        Returns:
            Processed dataframe
        """
        logger.info("Starting data processing pipeline...")
        self.df = df.copy()
        
        # Step 1: Data validation
        self._validate_coordinates()
        self._validate_required_fields()
        
        # Step 2: Data cleaning
        self._clean_data()
        self._add_region_column()
        
        # Step 3: Data enrichment
        self._add_computed_fields()
        
        # Step 4: Remove invalid records
        self.df = self._remove_invalid_records()
        
        logger.info(f"Processing complete. Final record count: {len(self.df)}")
        return self.df
    
    def _validate_coordinates(self) -> None:
        """Validate latitude and longitude values"""
        logger.info("Validating coordinates...")
        
        initial_count = len(self.df)
        
        # Check coordinate bounds
        valid_mask = (
            (self.df['latitude'] >= self.config.BRAZIL_BOUNDS['min_lat']) &
            (self.df['latitude'] <= self.config.BRAZIL_BOUNDS['max_lat']) &
            (self.df['longitude'] >= self.config.BRAZIL_BOUNDS['min_lon']) &
            (self.df['longitude'] <= self.config.BRAZIL_BOUNDS['max_lon'])
        )
        
        invalid_count = (~valid_mask).sum()
        self.validation_report['invalid_coordinates'] = invalid_count
        
        if invalid_count > 0:
            logger.warning(f"Found {invalid_count} records with invalid coordinates")
            self.df = self.df[valid_mask]
        
        logger.info(f"✓ Coordinate validation passed: {len(self.df)}/{initial_count} records valid")
    
    def _validate_required_fields(self) -> None:
        """Validate that required fields are present"""
        logger.info("Validating required fields...")
        
        required_fields = ['latitude', 'longitude', 'state_code']
        missing_fields = [f for f in required_fields if f not in self.df.columns]
        
        if missing_fields:
            raise ValueError(f"Missing required fields: {missing_fields}")
        
        # Check for null values in required fields
        for field in required_fields:
            null_count = self.df[field].isnull().sum()
            if null_count > 0:
                logger.warning(f"Found {null_count} null values in {field}")
                self.df = self.df.dropna(subset=[field])
        
        logger.info("✓ All required fields present and validated")
    
    def _clean_data(self) -> None:
        """Clean data by removing duplicates and standardizing formats"""
        logger.info("Cleaning data...")
        
        # Standardize state codes to uppercase
        if 'state_code' in self.df.columns:
            self.df['state_code'] = self.df['state_code'].str.upper()
        
        # Remove duplicates based on coordinates
        initial_count = len(self.df)
        self.df = self.df.drop_duplicates(
            subset=['latitude', 'longitude', 'state_code'],
            keep='first'
        )
        
        duplicates_removed = initial_count - len(self.df)
        logger.info(f"✓ Removed {duplicates_removed} duplicate records")
    
    def _add_region_column(self) -> None:
        """Add region information based on state code"""
        logger.info("Adding region information...")
        
        def get_region(state_code):
            return self.config.get_region_for_state(state_code)
        
        if 'region' not in self.df.columns:
            self.df['region'] = self.df['state_code'].apply(get_region)
        
        # Verify all regions are mapped
        unknown_regions = self.df[self.df['region'] == 'Unknown'].shape[0]
        if unknown_regions > 0:
            logger.warning(f"Found {unknown_regions} records with unknown region")
        
        logger.info("✓ Region information added")
    
    def _add_computed_fields(self) -> None:
        """Add computed/derived fields"""
        logger.info("Adding computed fields...")
        
        # Add state name
        if 'state_name' not in self.df.columns:
            self.df['state_name'] = self.df['state_code'].map(
                self.config.STATE_NAMES
            )
        
        # Add processed date
        self.df['processed_date'] = datetime.now().strftime('%Y-%m-%d')
        
        # Round coordinates to 6 decimal places for consistency
        self.df['latitude'] = self.df['latitude'].round(6)
        self.df['longitude'] = self.df['longitude'].round(6)
        
        logger.info("✓ Computed fields added")
    
    def _remove_invalid_records(self) -> pd.DataFrame:
        """Remove records marked as invalid during processing"""
        # Remove rows with null values in critical columns
        critical_columns = ['latitude', 'longitude', 'state_code']
        df_clean = self.df.dropna(subset=critical_columns)
        
        removed_count = len(self.df) - len(df_clean)
        if removed_count > 0:
            logger.info(f"✓ Removed {removed_count} invalid records")
        
        return df_clean
    
    def organize_by_state(self) -> Dict[str, pd.DataFrame]:
        """
        Organize processed data by state
        
        Returns:
            Dictionary mapping state codes to dataframes
        """
        logger.info("Organizing data by state...")
        
        grouped = {}
        for state_code in self.df['state_code'].unique():
            state_data = self.df[self.df['state_code'] == state_code]
            grouped[state_code] = state_data
            logger.debug(f"  {state_code}: {len(state_data)} towers")
        
        logger.info(f"✓ Data organized into {len(grouped)} states")
        return grouped
    
    def organize_by_region(self) -> Dict[str, pd.DataFrame]:
        """
        Organize processed data by region
        
        Returns:
            Dictionary mapping regions to dataframes
        """
        logger.info("Organizing data by region...")
        
        grouped = {}
        for region in self.config.BRAZILIAN_REGIONS.keys():
            region_data = self.df[self.df['region'] == region]
            grouped[region] = region_data
            logger.debug(f"  {region}: {len(region_data)} towers")
        
        logger.info(f"✓ Data organized into {len(grouped)} regions")
        return grouped
    
    def get_statistics(self) -> Dict:
        """Generate statistics about the tower distribution"""
        logger.info("Generating statistics...")
        
        stats = {
            'total_towers': len(self.df),
            'towers_by_state': self.df['state_code'].value_counts().to_dict(),
            'towers_by_region': self.df['region'].value_counts().to_dict(),
            'towers_by_operator': self.df.get('operator', pd.Series()).value_counts().to_dict(),
            'coverage_states': self.df['state_code'].nunique(),
            'coverage_regions': self.df['region'].nunique(),
            'avg_latitude': self.df['latitude'].mean(),
            'avg_longitude': self.df['longitude'].mean(),
        }
        
        return stats
    
    def save_processed_data(self, output_formats: Optional[List[str]] = None) -> Dict[Path, str]:
        """
        Save processed data in multiple formats
        
        Args:
            output_formats: List of formats ('csv', 'geojson', 'excel', 'parquet')
        
        Returns:
            Dictionary mapping file paths to formats
        """
        if output_formats is None:
            output_formats = ['csv', 'geojson']
        
        saved_files = {}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save by state
        for state_code, state_data in self.organize_by_state().items():
            if 'csv' in output_formats:
                filepath = self.config.PROCESSED_DATA_DIR / f"towers_{state_code}_{timestamp}.csv"
                state_data.to_csv(filepath, index=False, encoding='utf-8')
                saved_files[filepath] = 'csv'
                logger.debug(f"Saved CSV: {filepath}")
        
        # Save overall summary
        if 'csv' in output_formats:
            filepath = self.config.PROCESSED_DATA_DIR / f"towers_all_{timestamp}.csv"
            self.df.to_csv(filepath, index=False, encoding='utf-8')
            saved_files[filepath] = 'csv'
            logger.info(f"Saved complete dataset: {filepath}")
        
        # Save as GeoJSON
        if 'geojson' in output_formats:
            filepath = self._save_as_geojson(timestamp)
            saved_files[filepath] = 'geojson'
        
        return saved_files
    
    def _save_as_geojson(self, timestamp: str) -> Path:
        """Save data as GeoJSON format"""
        from shapely.geometry import Point
        import json
        
        features = []
        for _, row in self.df.iterrows():
            feature = {
                'type': 'Feature',
                'properties': {
                    'tower_id': row.get('tower_id', ''),
                    'state': row.get('state_code', ''),
                    'state_name': row.get('state_name', ''),
                    'region': row.get('region', ''),
                    'municipality': row.get('municipality', ''),
                    'operator': row.get('operator', ''),
                    'maintenance_provider': row.get('maintenance_provider', ''),
                },
                'geometry': {
                    'type': 'Point',
                    'coordinates': [float(row['longitude']), float(row['latitude'])]
                }
            }
            features.append(feature)
        
        geojson_data = {
            'type': 'FeatureCollection',
            'features': features
        }
        
        filepath = self.config.PROCESSED_DATA_DIR / f"towers_{timestamp}.geojson"
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(geojson_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Saved GeoJSON: {filepath}")
        return filepath
    
    def consolidate_multiple_sources(self, sources: List[pd.DataFrame]) -> pd.DataFrame:
        """
        Consolidate data from multiple sources
        
        Args:
            sources: List of DataFrames from different sources
            
        Returns:
            Consolidated DataFrame
        """
        logger.info(f"Consolidating data from {len(sources)} sources...")
        
        if not sources:
            return pd.DataFrame()
        
        # Filter out empty DataFrames
        valid_sources = [df for df in sources if not df.empty]
        
        if not valid_sources:
            logger.warning("No valid sources to consolidate")
            return pd.DataFrame()
        
        # Standardize columns across sources
        common_cols = set(valid_sources[0].columns)
        for df in valid_sources[1:]:
            common_cols = common_cols.intersection(set(df.columns))
        
        # Concatenate with common columns
        consolidated = pd.concat([df[list(common_cols)] for df in valid_sources], ignore_index=True)
        
        # Remove duplicates
        consolidated = self._remove_invalid_records(consolidated)
        
        logger.info(f"✓ Consolidated {len(consolidated)} records from {len(valid_sources)} sources")
        return consolidated
    
    def generate_tower_coordinates_from_zones(self, zones_df: pd.DataFrame) -> pd.DataFrame:
        """
        Generate individual tower coordinates from maintenance zones
        
        Args:
            zones_df: DataFrame with zone information (name, center_lat, center_lon, radius, towers)
            
        Returns:
            DataFrame with individual tower coordinates
        """
        logger.info("Generating tower coordinates from zones...")
        
        import numpy as np
        
        towers = []
        tower_id_counter = 1
        np.random.seed(42)  # For reproducibility
        
        for _, zone in zones_df.iterrows():
            zone_name = zone.get('name', f"Zone_{tower_id_counter}")
            center_lat = zone.get('center_lat', -15.0)
            center_lon = zone.get('center_lon', -50.0)
            radius = zone.get('radius', 1.0)
            num_towers = int(zone.get('towers', 0))
            
            for i in range(num_towers):
                # Gaussian distribution around zone center
                angle = np.random.uniform(0, 2 * np.pi)
                distance = abs(np.random.normal(0, radius / 3))
                distance = min(distance, radius * 0.9)
                
                # Convert to lat/lon offset
                lat_offset = distance * np.cos(angle) / 111.0
                lon_offset = distance * np.sin(angle) / (111.0 * np.cos(np.radians(center_lat)))
                
                lat = center_lat + lat_offset
                lon = center_lon + lon_offset
                
                tower = {
                    'tower_id': f"NCA-{str(tower_id_counter).zfill(6)}",
                    'latitude': round(lat, 6),
                    'longitude': round(lon, 6),
                    'maintenance_zone': zone_name,
                }
                
                towers.append(tower)
                tower_id_counter += 1
        
        df_towers = pd.DataFrame(towers)
        logger.info(f"✓ Generated {len(df_towers)} tower coordinates")
        return df_towers
    
    def validate_tower_distribution(self, df: pd.DataFrame, expected_count: int = 18000) -> Dict:
        """
        Validate tower distribution matches expected counts
        
        Args:
            df: DataFrame with tower data
            expected_count: Expected total number of towers
            
        Returns:
            Dictionary with validation results
        """
        logger.info(f"Validating tower distribution (expected: {expected_count})...")
        
        actual_count = len(df)
        validation = {
            'expected_count': expected_count,
            'actual_count': actual_count,
            'difference': actual_count - expected_count,
            'percentage_match': (actual_count / expected_count * 100) if expected_count > 0 else 0,
            'is_valid': abs(actual_count - expected_count) <= (expected_count * 0.05),  # 5% tolerance
        }
        
        if 'region' in df.columns:
            validation['towers_by_region'] = df['region'].value_counts().to_dict()
        
        if 'maintenance_zone' in df.columns:
            validation['towers_by_zone'] = df['maintenance_zone'].value_counts().to_dict()
        
        logger.info(f"✓ Validation complete: {validation['actual_count']}/{validation['expected_count']} towers")
        return validation


def process_towers_command(df: pd.DataFrame, save: bool = True) -> pd.DataFrame:
    """Command interface for processing towers"""
    processor = DataProcessor()
    df_processed = processor.process_data(df)
    
    if save:
        processor.save_processed_data()
    
    # Print statistics
    stats = processor.get_statistics()
    logger.info(f"\n=== Processing Statistics ===")
    logger.info(f"Total Towers: {stats['total_towers']}")
    logger.info(f"States Covered: {stats['coverage_states']}")
    logger.info(f"Regions Covered: {stats['coverage_regions']}")
    
    return df_processed


if __name__ == '__main__':
    # Example usage
    sample_df = pd.DataFrame({
        'tower_id': ['T001', 'T002'],
        'latitude': [-23.5505, -22.9068],
        'longitude': [-46.6333, -43.1729],
        'state_code': ['SP', 'RJ'],
    })
    
    processor = DataProcessor()
    processed = processor.process_data(sample_df)
    print(processed)
