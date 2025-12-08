"""
Enhanced Data Fetcher with External Sources
Integrates ANATEL, OpenCellID, and web scraping for maximum coverage
"""

import logging
import pandas as pd
import numpy as np
import requests
import time
from typing import List, Dict, Optional
from pathlib import Path
from datetime import datetime
import json

# Optional imports
try:
    import dask.dataframe as dd
    DASK_AVAILABLE = True
except ImportError:
    DASK_AVAILABLE = False
    logging.warning("dask not available - OpenCellID processing will be limited")

try:
    from bs4 import BeautifulSoup
    BEAUTIFULSOUP_AVAILABLE = True
except ImportError:
    BEAUTIFULSOUP_AVAILABLE = False
    logging.warning("beautifulsoup4 not available - web scraping will be limited")

from config import config

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

PROJECT_ROOT = Path(__file__).parent.parent.parent.parent.parent
DATA_DIR = PROJECT_ROOT / "data"


class ANATELFetcher:
    """Fetch tower data from ANATEL Mosaico System and Dados Abertos"""
    
    def __init__(self):
        self.anatel_api_base = "https://sistemas.anatel.gov.br/se/public/view/b/licenciamento.php"
        self.dados_abertos_base = "https://dados.gov.br/dataset"
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': config.USER_AGENT})
        self.timeout = 30
    
    def fetch_anatel_towers(self, state: str) -> List[Dict]:
        """
        Fetch ANATEL towers for a specific state
        
        Args:
            state: Brazilian state code (e.g., 'SP', 'BA')
            
        Returns:
            List of tower dictionaries
        """
        logger.info(f"Fetching ANATEL towers for state: {state}")
        
        towers = []
        
        try:
            # Try to parse existing ANATEL CSV files
            anatel_dir = DATA_DIR / "raw" / "anatel_comprehensive"
            
            # Check for tower_stations.csv
            tower_csv = anatel_dir / "towers" / "tower_stations.csv"
            if tower_csv.exists():
                towers = self.parse_anatel_csv(tower_csv, state)
            
            # If no local data, try API (placeholder for actual implementation)
            if not towers:
                towers = self._query_anatel_api(state)
            
            logger.info(f"✓ Fetched {len(towers)} ANATEL towers for {state}")
            
        except Exception as e:
            logger.error(f"Error fetching ANATEL towers for {state}: {str(e)}")
        
        return towers
    
    def parse_anatel_csv(self, filepath: Path, state_filter: Optional[str] = None) -> List[Dict]:
        """
        Parse ANATEL CSV file
        
        Args:
            filepath: Path to ANATEL CSV file
            state_filter: Optional state code to filter by
            
        Returns:
            List of tower dictionaries
        """
        try:
            # Try reading as CSV
            df = pd.read_csv(filepath, low_memory=False, encoding='utf-8', errors='ignore')
            
            towers = []
            for _, row in df.iterrows():
                tower = {
                    'tower_id': str(row.get('tower_id', row.get('id', ''))),
                    'latitude': float(row.get('latitude', row.get('lat', 0))),
                    'longitude': float(row.get('longitude', row.get('lon', row.get('lng', 0)))),
                    'state_code': str(row.get('state', row.get('state_code', row.get('uf', '')))),
                    'data_source': 'ANATEL',
                }
                
                # Filter by state if specified
                if state_filter and tower['state_code'].upper() != state_filter.upper():
                    continue
                
                towers.append(tower)
            
            return towers
            
        except Exception as e:
            logger.error(f"Error parsing ANATEL CSV: {str(e)}")
            return []
    
    def _query_anatel_api(self, state: str) -> List[Dict]:
        """
        Query ANATEL API (placeholder for actual API integration)
        
        Note: Actual ANATEL API may require authentication
        """
        logger.debug(f"ANATEL API query for {state} (placeholder)")
        
        # Placeholder - in production, implement actual API call
        # Example:
        # url = f"{self.anatel_api_base}/api/towers"
        # params = {'state': state, 'format': 'json'}
        # response = self.session.get(url, params=params, timeout=self.timeout)
        # return response.json()
        
        return []
    
    def match_anatel_to_nova_corrente(self, anatel_df: pd.DataFrame, nc_df: pd.DataFrame, 
                                     max_distance_m: float = 100) -> pd.DataFrame:
        """
        Match ANATEL towers to Nova Corrente towers based on coordinates
        
        Args:
            anatel_df: DataFrame with ANATEL tower data
            nc_df: DataFrame with Nova Corrente tower data
            max_distance_m: Maximum distance in meters for matching
            
        Returns:
            DataFrame with matched towers
        """
        logger.info("Matching ANATEL towers to Nova Corrente towers...")
        
        try:
            from geopy.distance import geodesic
        except ImportError:
            # Fallback distance calculation
            import numpy as np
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
        
        matched = []
        
        for _, nc_tower in nc_df.iterrows():
            nc_lat = nc_tower.get('latitude')
            nc_lon = nc_tower.get('longitude')
            
            if pd.isna(nc_lat) or pd.isna(nc_lon):
                continue
            
            # Find nearest ANATEL tower
            min_distance = float('inf')
            nearest_anatel = None
            
            for _, anatel_tower in anatel_df.iterrows():
                anatel_lat = anatel_tower.get('latitude')
                anatel_lon = anatel_tower.get('longitude')
                
                if pd.isna(anatel_lat) or pd.isna(anatel_lon):
                    continue
                
                distance = geodesic((nc_lat, nc_lon), (anatel_lat, anatel_lon)).meters
                
                if distance < min_distance and distance <= max_distance_m:
                    min_distance = distance
                    nearest_anatel = anatel_tower.to_dict()
            
            if nearest_anatel:
                match = {
                    **nc_tower.to_dict(),
                    'anatel_tower_id': nearest_anatel.get('tower_id'),
                    'anatel_latitude': nearest_anatel.get('latitude'),
                    'anatel_longitude': nearest_anatel.get('longitude'),
                    'match_distance_m': min_distance,
                    'matched': True,
                }
                matched.append(match)
        
        df_matched = pd.DataFrame(matched)
        logger.info(f"✓ Matched {len(df_matched)} towers")
        
        return df_matched


class OpenCellIDFetcher:
    """Fetch and process OpenCellID database (40M+ records)"""
    
    def __init__(self):
        self.opencellid_url = "https://github.com/plotly/dash-world-cell-towers"
        self.brazil_bounds = {
            'min_lat': -33.75,
            'max_lat': 5.27,
            'min_lon': -73.99,
            'max_lon': -28.84
        }
    
    def fetch_opencellid_brazil(self, sample_size: Optional[int] = 1000000) -> pd.DataFrame:
        """
        Fetch OpenCellID data for Brazil
        
        Args:
            sample_size: Number of records to sample (None = all)
            
        Returns:
            DataFrame with OpenCellID tower data
        """
        logger.info("Fetching OpenCellID data for Brazil...")
        
        # Check for local OpenCellID data
        opencellid_dir = DATA_DIR / "raw"
        opencellid_files = list(opencellid_dir.glob("**/*opencellid*.csv"))
        opencellid_files.extend(list(opencellid_dir.glob("**/*cell*tower*.csv")))
        
        if opencellid_files:
            logger.info(f"Found {len(opencellid_files)} OpenCellID files locally")
            # Use first available file
            return self._process_opencellid_file(opencellid_files[0], sample_size)
        
        # If no local data, return empty DataFrame
        logger.warning("No OpenCellID data found locally")
        return pd.DataFrame()
    
    def _process_opencellid_file(self, filepath: Path, sample_size: Optional[int] = None) -> pd.DataFrame:
        """Process OpenCellID CSV file with Dask for large datasets"""
        logger.info(f"Processing OpenCellID file: {filepath.name}")
        
        try:
            if DASK_AVAILABLE and sample_size:
                # Use Dask for large file processing
                df = dd.read_csv(filepath, sample=sample_size)
                
                # Filter for Brazil bounds
                df = df[
                    (df['lat'] >= self.brazil_bounds['min_lat']) &
                    (df['lat'] <= self.brazil_bounds['max_lat']) &
                    (df['lon'] >= self.brazil_bounds['min_lon']) &
                    (df['lon'] <= self.brazil_bounds['max_lon'])
                ]
                
                # Convert to pandas
                df = df.compute()
                
            else:
                # Use pandas for smaller files
                df = pd.read_csv(filepath, nrows=sample_size, low_memory=False)
                
                # Filter for Brazil bounds
                df = df[
                    (df['lat'] >= self.brazil_bounds['min_lat']) &
                    (df['lat'] <= self.brazil_bounds['max_lat']) &
                    (df['lon'] >= self.brazil_bounds['min_lon']) &
                    (df['lon'] <= self.brazil_bounds['max_lon'])
                ]
            
            # Standardize column names
            column_map = {
                'lat': 'latitude',
                'lon': 'longitude',
                'lng': 'longitude',
                'cell_id': 'tower_id',
                'radio': 'radio_type',
            }
            
            df = df.rename(columns=column_map)
            
            # Add data source
            df['data_source'] = 'OpenCellID'
            
            logger.info(f"✓ Processed {len(df)} OpenCellID records for Brazil")
            return df
            
        except Exception as e:
            logger.error(f"Error processing OpenCellID file: {str(e)}")
            return pd.DataFrame()
    
    def filter_by_region(self, df: pd.DataFrame, region: str) -> pd.DataFrame:
        """Filter OpenCellID data by Brazilian region"""
        # Region bounds (approximate)
        region_bounds = {
            'Southeast': {'min_lat': -25.0, 'max_lat': -15.0, 'min_lon': -52.0, 'max_lon': -38.0},
            'Northeast': {'min_lat': -18.0, 'max_lat': -2.0, 'min_lon': -46.0, 'max_lon': -34.0},
            'South': {'min_lat': -34.0, 'max_lat': -25.0, 'min_lon': -58.0, 'max_lon': -48.0},
            'Central-West': {'min_lat': -24.0, 'max_lat': -7.0, 'min_lon': -61.0, 'max_lon': -45.0},
            'North': {'min_lat': -11.0, 'max_lat': 5.0, 'min_lon': -74.0, 'max_lon': -45.0},
        }
        
        if region not in region_bounds:
            return df
        
        bounds = region_bounds[region]
        filtered = df[
            (df['latitude'] >= bounds['min_lat']) &
            (df['latitude'] <= bounds['max_lat']) &
            (df['longitude'] >= bounds['min_lon']) &
            (df['longitude'] <= bounds['max_lon'])
        ]
        
        return filtered
    
    def match_to_nova_corrente_zones(self, df: pd.DataFrame, zones: List[Dict]) -> pd.DataFrame:
        """
        Match OpenCellID towers to Nova Corrente maintenance zones
        
        Args:
            df: OpenCellID DataFrame
            zones: List of zone dictionaries with center and radius
            
        Returns:
            DataFrame with matched towers
        """
        logger.info("Matching OpenCellID towers to Nova Corrente zones...")
        
        try:
            from geopy.distance import geodesic
        except ImportError:
            # Fallback distance calculation
            import numpy as np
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
        
        matched = []
        
        for _, tower in df.iterrows():
            lat = tower.get('latitude')
            lon = tower.get('longitude')
            
            if pd.isna(lat) or pd.isna(lon):
                continue
            
            # Find which zone this tower belongs to
            for zone in zones:
                zone_center = (zone['center_lat'], zone['center_lon'])
                zone_radius_km = zone.get('radius', 1.0)
                
                distance_km = geodesic((lat, lon), zone_center).kilometers
                
                if distance_km <= zone_radius_km:
                    matched_tower = tower.to_dict()
                    matched_tower['maintenance_zone'] = zone.get('name')
                    matched_tower['zone_distance_km'] = distance_km
                    matched.append(matched_tower)
                    break
        
        df_matched = pd.DataFrame(matched)
        logger.info(f"✓ Matched {len(df_matched)} OpenCellID towers to zones")
        
        return df_matched
    
    def sample_large_dataset(self, df: pd.DataFrame, sample_size: int = 1000000) -> pd.DataFrame:
        """Sample large dataset for feasibility"""
        if len(df) <= sample_size:
            return df
        
        logger.info(f"Sampling {sample_size:,} records from {len(df):,} total records")
        return df.sample(n=sample_size, random_state=42)


class WebScraperFetcher:
    """Fetch tower data from web sources"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': config.USER_AGENT})
        self.timeout = 30
    
    def scrape_tower_maps(self, state: str) -> List[Dict]:
        """
        Scrape tower data from public map sources
        
        Args:
            state: Brazilian state code
            
        Returns:
            List of tower dictionaries
        """
        logger.info(f"Scraping tower maps for state: {state}")
        
        towers = []
        
        # Placeholder for web scraping implementation
        # In production, implement actual scraping from:
        # - mapadastorres.com
        # - Public tower databases
        # - Municipal infrastructure portals
        
        logger.debug(f"Web scraping for {state} (placeholder)")
        
        return towers
    
    def parse_geojson_sources(self, url: str) -> pd.DataFrame:
        """
        Parse GeoJSON from public sources
        
        Args:
            url: URL to GeoJSON file
            
        Returns:
            DataFrame with tower data
        """
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            geojson_data = response.json()
            
            towers = []
            if geojson_data.get('type') == 'FeatureCollection':
                for feature in geojson_data.get('features', []):
                    if feature.get('geometry', {}).get('type') == 'Point':
                        coords = feature['geometry']['coordinates']
                        props = feature.get('properties', {})
                        
                        tower = {
                            'tower_id': props.get('id', props.get('tower_id', '')),
                            'latitude': coords[1],
                            'longitude': coords[0],
                            'data_source': 'GeoJSON',
                            **props
                        }
                        towers.append(tower)
            
            return pd.DataFrame(towers)
            
        except Exception as e:
            logger.error(f"Error parsing GeoJSON from {url}: {str(e)}")
            return pd.DataFrame()
    
    def extract_from_municipal_apis(self) -> pd.DataFrame:
        """Extract tower data from municipal APIs"""
        logger.info("Extracting from municipal APIs...")
        
        # Placeholder for municipal API integration
        return pd.DataFrame()


class EnhancedDataFetcher:
    """Main class for enhanced data fetching from all external sources"""
    
    def __init__(self):
        self.anatel_fetcher = ANATELFetcher()
        self.opencellid_fetcher = OpenCellIDFetcher()
        self.web_scraper = WebScraperFetcher()
    
    def fetch_all_external_sources(self, states: Optional[List[str]] = None) -> Dict[str, pd.DataFrame]:
        """
        Fetch from all external data sources
        
        Args:
            states: List of state codes to fetch (None = all, but we'll check local files first)
            
        Returns:
            Dictionary mapping source names to DataFrames
        """
        logger.info("=" * 80)
        logger.info("CHECKING EXTERNAL DATA SOURCES")
        logger.info("=" * 80)
        
        results = {}
        
        # Check for ANATEL data locally first (skip API calls)
        logger.info("\n[1/3] Checking for ANATEL data...")
        anatel_dir = DATA_DIR / "raw" / "anatel_comprehensive" / "towers"
        tower_csv = anatel_dir / "tower_stations.csv" if anatel_dir.exists() else None
        
        if tower_csv and tower_csv.exists():
            try:
                towers = self.anatel_fetcher.parse_anatel_csv(tower_csv)
                if towers:
                    results['anatel'] = pd.DataFrame(towers)
                    logger.info(f"✓ ANATEL: {len(results['anatel'])} towers from local file")
                else:
                    results['anatel'] = pd.DataFrame()
            except Exception as e:
                logger.warning(f"Could not parse ANATEL file: {str(e)}")
                results['anatel'] = pd.DataFrame()
        else:
            results['anatel'] = pd.DataFrame()
            logger.info("No ANATEL data found locally")
        
        # Check for OpenCellID data locally
        logger.info("\n[2/3] Checking for OpenCellID data...")
        opencellid_df = self.opencellid_fetcher.fetch_opencellid_brazil(sample_size=100000)
        if not opencellid_df.empty:
            results['opencellid'] = opencellid_df
            logger.info(f"✓ OpenCellID: {len(results['opencellid'])} towers")
        else:
            results['opencellid'] = pd.DataFrame()
            logger.info("No OpenCellID data found locally")
        
        # Skip web scraping (not implemented)
        logger.info("\n[3/3] Web sources (skipped - not implemented)")
        results['web'] = pd.DataFrame()
        
        logger.info("=" * 80)
        logger.info("EXTERNAL SOURCE CHECK COMPLETE")
        logger.info("=" * 80)
        
        total_towers = sum(len(df) for df in results.values())
        if total_towers > 0:
            logger.info(f"Total towers from external sources: {total_towers:,}")
        else:
            logger.info("No external data sources available - will continue with Nova Corrente data only")
        
        return results


def main():
    """Example usage"""
    fetcher = EnhancedDataFetcher()
    results = fetcher.fetch_all_external_sources(['SP', 'RJ', 'BA'])
    
    for source, df in results.items():
        print(f"\n{source.upper()}: {len(df)} towers")
        if not df.empty:
            print(df.head())


if __name__ == '__main__':
    main()

