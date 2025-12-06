"""
Location Enricher
Enriches tower locations with additional metadata:
- Geocoding (addresses)
- Elevation data
- Weather stations
- Infrastructure data
- Demographics
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, Optional
from pathlib import Path
import requests

# Optional imports
try:
    from geopy.geocoders import Nominatim
    from geopy.distance import geodesic
    GEOPY_AVAILABLE = True
except ImportError:
    GEOPY_AVAILABLE = False
    logging.warning("geopy not available - geocoding will be limited")

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

PROJECT_ROOT = Path(__file__).parent.parent.parent.parent.parent
DATA_DIR = PROJECT_ROOT / "data"


class LocationEnricher:
    """Enrich tower locations with additional metadata"""
    
    def __init__(self):
        self.geocoder = None
        if GEOPY_AVAILABLE:
            try:
                self.geocoder = Nominatim(user_agent="nova-corrente-tower-enricher")
            except:
                logger.warning("Could not initialize geocoder")
    
    def enrich_with_geocoding(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Enrich with reverse geocoding (addresses)
        
        Args:
            df: DataFrame with 'latitude' and 'longitude' columns
            
        Returns:
            DataFrame with added address fields
        """
        logger.info("Enriching with geocoding...")
        
        if not GEOPY_AVAILABLE or self.geocoder is None:
            logger.warning("Geocoding not available - skipping")
            return df
        
        df = df.copy()
        
        # Add address columns
        df['address'] = None
        df['city'] = None
        df['state'] = None
        df['country'] = None
        df['postal_code'] = None
        
        # Geocode sample (limit to avoid rate limits)
        sample_size = min(100, len(df))
        sample_indices = np.random.choice(df.index, size=sample_size, replace=False)
        
        for idx in sample_indices:
            row = df.loc[idx]
            lat = row.get('latitude')
            lon = row.get('longitude')
            
            if pd.notna(lat) and pd.notna(lon):
                try:
                    location = self.geocoder.reverse((lat, lon), timeout=10)
                    
                    if location:
                        address = location.raw.get('address', {})
                        df.at[idx, 'address'] = location.address
                        df.at[idx, 'city'] = address.get('city') or address.get('town') or address.get('village')
                        df.at[idx, 'state'] = address.get('state')
                        df.at[idx, 'country'] = address.get('country')
                        df.at[idx, 'postal_code'] = address.get('postcode')
                
                except Exception as e:
                    logger.debug(f"Geocoding error for ({lat}, {lon}): {str(e)}")
        
        logger.info(f"✓ Geocoded {sample_size} locations")
        return df
    
    def enrich_with_elevation(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Enrich with elevation data
        
        Args:
            df: DataFrame with 'latitude' and 'longitude' columns
            
        Returns:
            DataFrame with added 'elevation_m' column
        """
        logger.info("Enriching with elevation data...")
        
        df = df.copy()
        df['elevation_m'] = None
        
        # Simple elevation estimation based on Brazilian regions
        # In production, use actual DEM data or elevation API
        
        def estimate_elevation(lat: float, lon: float) -> float:
            """Estimate elevation based on location (simplified)"""
            # Brazilian elevation ranges (approximate)
            # Coastal areas: 0-100m
            # Interior: 200-800m
            # Highlands: 800-1500m
            
            # Simple heuristic based on distance from coast
            # This is a placeholder - use actual elevation data in production
            
            # Approximate coast coordinates
            coast_lat = -23.0
            coast_lon = -45.0
            
            if pd.isna(lat) or pd.isna(lon):
                return np.nan
            
            # Distance from approximate coast
            if GEOPY_AVAILABLE:
                from geopy.distance import geodesic
                distance_km = geodesic((lat, lon), (coast_lat, coast_lon)).kilometers
            else:
                # Simple approximation
                distance_km = np.sqrt((lat - coast_lat)**2 + (lon - coast_lon)**2) * 111
            
            # Estimate elevation (simplified model)
            if distance_km < 50:
                elevation = np.random.uniform(0, 100)
            elif distance_km < 200:
                elevation = np.random.uniform(100, 500)
            else:
                elevation = np.random.uniform(500, 1200)
            
            return round(elevation, 1)
        
        df['elevation_m'] = df.apply(
            lambda row: estimate_elevation(row.get('latitude'), row.get('longitude')),
            axis=1
        )
        
        logger.info("✓ Added elevation estimates")
        return df
    
    def enrich_with_weather_stations(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Enrich with nearest weather station information
        
        Args:
            df: DataFrame with 'latitude' and 'longitude' columns
            
        Returns:
            DataFrame with added weather station fields
        """
        logger.info("Enriching with weather station data...")
        
        df = df.copy()
        
        # Add weather station columns
        df['nearest_weather_station_id'] = None
        df['nearest_weather_station_distance_km'] = None
        
        # Load weather station data if available
        weather_stations_file = DATA_DIR / "raw" / "weather" / "weather_stations.csv"
        
        if weather_stations_file.exists():
            try:
                stations_df = pd.read_csv(weather_stations_file)
                
                if GEOPY_AVAILABLE:
                    from geopy.distance import geodesic
                    
                    for idx, row in df.iterrows():
                        lat = row.get('latitude')
                        lon = row.get('longitude')
                        
                        if pd.notna(lat) and pd.notna(lon):
                            min_distance = float('inf')
                            nearest_station = None
                            
                            for _, station in stations_df.iterrows():
                                station_lat = station.get('latitude')
                                station_lon = station.get('longitude')
                                
                                if pd.notna(station_lat) and pd.notna(station_lon):
                                    distance = geodesic((lat, lon), (station_lat, station_lon)).kilometers
                                    
                                    if distance < min_distance:
                                        min_distance = distance
                                        nearest_station = station
                            
                            if nearest_station is not None:
                                df.at[idx, 'nearest_weather_station_id'] = nearest_station.get('station_id', '')
                                df.at[idx, 'nearest_weather_station_distance_km'] = round(min_distance, 2)
                
            except Exception as e:
                logger.error(f"Error loading weather stations: {str(e)}")
        else:
            logger.warning("Weather station data not found - skipping enrichment")
        
        logger.info("✓ Added weather station information")
        return df
    
    def enrich_with_infrastructure(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Enrich with infrastructure data (roads, power lines, etc.)
        
        Args:
            df: DataFrame with tower data
            
        Returns:
            DataFrame with added infrastructure fields
        """
        logger.info("Enriching with infrastructure data...")
        
        df = df.copy()
        
        # Add infrastructure columns
        df['near_highway'] = False
        df['near_power_line'] = False
        df['infrastructure_score'] = 0.0
        
        # Placeholder for infrastructure enrichment
        # In production, use actual infrastructure datasets (OpenStreetMap, etc.)
        
        # Simple heuristic: towers in certain regions are more likely near infrastructure
        if 'region' in df.columns:
            df['infrastructure_score'] = df['region'].apply(
                lambda r: 0.8 if r in ['Southeast', 'South'] else 0.5
            )
        
        logger.info("✓ Added infrastructure information")
        return df
    
    def enrich_with_demographics(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Enrich with demographic data (population density, GDP, etc.)
        
        Args:
            df: DataFrame with tower data
            
        Returns:
            DataFrame with added demographic fields
        """
        logger.info("Enriching with demographic data...")
        
        df = df.copy()
        
        # Add demographic columns
        df['population_density_per_km2'] = None
        df['gdp_per_capita'] = None
        df['urban_area'] = False
        
        # Load demographic data if available
        demo_file = DATA_DIR / "raw" / "demographics" / "brazil_demographics.csv"
        
        if demo_file.exists():
            try:
                demo_df = pd.read_csv(demo_file)
                
                # Merge by state or region
                if 'state_code' in df.columns and 'state_code' in demo_df.columns:
                    df = df.merge(
                        demo_df[['state_code', 'population_density', 'gdp_per_capita']],
                        on='state_code',
                        how='left'
                    )
                    df['population_density_per_km2'] = df['population_density']
                
            except Exception as e:
                logger.error(f"Error loading demographic data: {str(e)}")
        else:
            # Use region-based estimates
            region_demographics = {
                'Southeast': {'pop_density': 87.0, 'gdp_per_capita': 25000},
                'South': {'pop_density': 48.0, 'gdp_per_capita': 22000},
                'Northeast': {'pop_density': 34.0, 'gdp_per_capita': 12000},
                'Central-West': {'pop_density': 8.0, 'gdp_per_capita': 18000},
                'North': {'pop_density': 4.0, 'gdp_per_capita': 15000},
            }
            
            if 'region' in df.columns:
                for region, demo in region_demographics.items():
                    mask = df['region'] == region
                    df.loc[mask, 'population_density_per_km2'] = demo['pop_density']
                    df.loc[mask, 'gdp_per_capita'] = demo['gdp_per_capita']
        
        # Urban area classification
        if 'population_density_per_km2' in df.columns:
            df['urban_area'] = df['population_density_per_km2'] > 50
        
        logger.info("✓ Added demographic information")
        return df
    
    def enrich_all(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Apply all enrichment methods
        
        Args:
            df: DataFrame with tower data
            
        Returns:
            Fully enriched DataFrame
        """
        logger.info("=" * 80)
        logger.info("APPLYING ALL ENRICHMENT METHODS")
        logger.info("=" * 80)
        
        df_enriched = df.copy()
        
        # Apply all enrichment methods
        df_enriched = self.enrich_with_elevation(df_enriched)
        df_enriched = self.enrich_with_weather_stations(df_enriched)
        df_enriched = self.enrich_with_infrastructure(df_enriched)
        df_enriched = self.enrich_with_demographics(df_enriched)
        
        # Geocoding is optional and rate-limited, so do it last
        # df_enriched = self.enrich_with_geocoding(df_enriched)
        
        logger.info("=" * 80)
        logger.info("ENRICHMENT COMPLETE")
        logger.info("=" * 80)
        
        return df_enriched


def main():
    """Example usage"""
    # Create sample data
    sample_towers = pd.DataFrame({
        'tower_id': ['T001', 'T002', 'T003'],
        'latitude': [-23.5505, -22.9068, -19.9167],
        'longitude': [-46.6333, -43.1729, -43.9345],
        'region': ['Southeast', 'Southeast', 'Southeast'],
        'state_code': ['SP', 'RJ', 'MG'],
    })
    
    enricher = LocationEnricher()
    enriched = enricher.enrich_all(sample_towers)
    
    print(enriched[['tower_id', 'elevation_m', 'population_density_per_km2', 'urban_area']])


if __name__ == '__main__':
    main()

