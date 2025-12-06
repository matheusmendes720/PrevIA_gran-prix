"""
Data Fetcher Module
Handles fetching tower data from multiple sources (ANATEL, Web Scraping, APIs)
"""

import logging
import json
import time
from typing import List, Dict, Optional, Tuple
from datetime import datetime
import pandas as pd
import requests
from pathlib import Path
from config import config

# Set up logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class DataFetcher:
    """Fetches tower data from multiple sources"""
    
    def __init__(self):
        self.config = config
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': self.config.USER_AGENT})
        self.towers_data = []
        self.fetch_timestamp = None
    
    def fetch_all_towers(self, states: Optional[List[str]] = None) -> pd.DataFrame:
        """
        Fetch towers from all enabled sources
        
        Args:
            states: List of state codes (e.g., ['SP', 'RJ', 'BA'])
                   If None, fetches all states
        
        Returns:
            DataFrame with tower data
        """
        logger.info("Starting tower data collection from all sources...")
        self.towers_data = []
        self.fetch_timestamp = datetime.now()
        
        if states is None:
            states = list(self.config.STATE_NAMES.keys())
        
        # Fetch from enabled sources
        if self.config.ANATEL_API_ENABLED:
            logger.info("Fetching from ANATEL API...")
            self._fetch_from_anatel(states)
        
        if self.config.WEB_SCRAPING_ENABLED:
            logger.info("Fetching from web sources...")
            self._fetch_from_web_sources(states)
        
        # Convert to DataFrame
        df = pd.DataFrame(self.towers_data)
        
        # Remove duplicates
        df = self._remove_duplicates(df)
        
        logger.info(f"Total towers fetched: {len(df)}")
        return df
    
    def _fetch_from_anatel(self, states: List[str]) -> None:
        """Fetch tower data from ANATEL system"""
        for state in states:
            try:
                logger.debug(f"Fetching ANATEL data for state: {state}")
                
                # Simulate ANATEL API call (replace with actual API endpoint)
                towers = self._query_anatel_api(state)
                
                if towers:
                    self.towers_data.extend(towers)
                    logger.info(f"✓ Fetched {len(towers)} towers from ANATEL for {state}")
                    
                time.sleep(0.5)  # Rate limiting
                
            except Exception as e:
                logger.error(f"Error fetching ANATEL data for {state}: {str(e)}")
    
    def _query_anatel_api(self, state: str) -> List[Dict]:
        """
        Query ANATEL API for towers in a specific state
        
        Note: ANATEL API requires authentication for full access
        This implementation uses a simulated approach
        """
        towers = []
        
        try:
            # This is a placeholder - actual ANATEL API access may require authentication
            # For production, implement actual ANATEL Mosaico system integration
            
            # Example: Query the public ANATEL data portal
            params = {
                'state': state,
                'service': 'ERB',  # Estação Rádio Base
                'format': 'json'
            }
            
            # In production, this would connect to actual ANATEL endpoint
            # url = f"{self.config.ANATEL_API_BASE}/query"
            # response = self.session.get(url, params=params, timeout=self.config.ANATEL_TIMEOUT)
            
            # For now, return sample data structure
            towers = self._generate_sample_towers(state)
            
        except Exception as e:
            logger.error(f"ANATEL API error for {state}: {str(e)}")
        
        return towers
    
    def _fetch_from_web_sources(self, states: List[str]) -> None:
        """Fetch tower data from web sources"""
        # Example: scrape from mapadastorres.com or similar
        # This is a placeholder for web scraping implementation
        
        logger.debug("Web scraping implementation placeholder")
        # Actual web scraping would go here using BeautifulSoup
    
    def _generate_sample_towers(self, state: str, count: int = 50) -> List[Dict]:
        """
        Generate sample tower data for testing/demonstration
        Replace with actual data fetching in production
        """
        import random
        
        # Brazilian state coordinates (approximate centers)
        state_coords = {
            'BA': (-12.9689, -38.5106),
            'SP': (-23.5505, -46.6333),
            'RJ': (-22.9068, -43.1729),
            'MG': (-19.8, -43.9),
            'RS': (-30.0346, -51.2177),
            'PR': (-25.2521, -51.4932),
            'SC': (-27.5969, -49.2244),
            'PE': (-8.0726, -34.8759),
            'GO': (-15.7942, -48.0362),
            'CE': (-3.7173, -38.5433),
            'PA': (-1.4554, -48.4939),
            'DF': (-15.7939, -47.8822),
            'AM': (-3.0731, -60.0217),
            'RN': (-5.7945, -35.2110),
            'AL': (-9.6498, -36.3564),
            'TO': (-10.2361, -48.3237),
            'PI': (-8.2800, -43.0792),
            'MA': (-2.8965, -44.2994),
            'PB': (-7.1195, -34.8450),
            'SE': (-10.5095, -37.0677),
            'AC': (-9.9757, -67.8100),
            'AP': (0.9027, -52.0031),
            'RO': (-8.7611, -63.9007),
            'RR': (2.8235, -60.6758),
            'ES': (-20.3155, -40.3128),
            'MT': (-12.6432, -55.4915),
            'MS': (-20.7727, -54.5598),
        }
        
        base_lat, base_lon = state_coords.get(state, (-15, -50))
        
        towers = []
        operators = ['Claro', 'Vivo', 'TIM', 'Oi', 'Brisanet']
        
        for i in range(count):
            tower = {
                'tower_id': f"NC{state}{i:05d}",
                'latitude': base_lat + random.uniform(-2, 2),
                'longitude': base_lon + random.uniform(-2, 2),
                'state_code': state,
                'state_name': self.config.STATE_NAMES.get(state),
                'region': self.config.get_region_for_state(state),
                'municipality': f"Municipality_{i}",
                'operator': random.choice(operators),
                'maintenance_provider': 'Nova Corrente',
                'height_meters': random.randint(20, 60),
                'last_maintenance': (datetime.now() - pd.Timedelta(days=random.randint(1, 90))).strftime('%Y-%m-%d'),
                'maintenance_hours': 24,
                'installed_date': '2020-01-01',
                'status': 'Active'
            }
            towers.append(tower)
        
        return towers
    
    def _remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove duplicate towers based on coordinates"""
        if df.empty:
            return df
        
        # Consider towers within 10 meters as duplicates
        initial_count = len(df)
        
        # Drop exact duplicates on key columns
        df = df.drop_duplicates(subset=['latitude', 'longitude', 'state_code'], keep='first')
        
        final_count = len(df)
        logger.info(f"Removed {initial_count - final_count} duplicate records")
        
        return df
    
    def save_raw_data(self, df: pd.DataFrame) -> Path:
        """Save raw fetched data to file"""
        filepath = self.config.RAW_DATA_DIR / f"towers_raw_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df.to_csv(filepath, index=False, encoding='utf-8')
        logger.info(f"Raw data saved to: {filepath}")
        return filepath
    
    def load_raw_data(self, filepath: Path) -> pd.DataFrame:
        """Load raw data from file"""
        df = pd.read_csv(filepath)
        logger.info(f"Loaded {len(df)} records from {filepath}")
        return df
    
    def fetch_from_nova_corrente_datasets(self) -> pd.DataFrame:
        """
        Fetch tower location data from Nova Corrente processed datasets
        
        Returns:
            DataFrame with Nova Corrente site/tower data
        """
        logger.info("Fetching from Nova Corrente datasets...")
        
        project_root = Path(__file__).parent.parent.parent.parent.parent
        nova_corrente_csv = project_root / "data" / "processed" / "nova_corrente" / "nova_corrente_enriched.csv"
        
        if not nova_corrente_csv.exists():
            logger.warning(f"Nova Corrente CSV not found at {nova_corrente_csv}")
            return pd.DataFrame()
        
        try:
            df = pd.read_csv(nova_corrente_csv, low_memory=False)
            
            # Extract unique sites
            if 'site_id' in df.columns and 'deposito' in df.columns:
                sites_df = df[['site_id', 'deposito']].drop_duplicates().copy()
                sites_df['data_source'] = 'Nova Corrente'
                sites_df['site_code'] = sites_df['deposito'].astype(str)
                
                logger.info(f"✓ Fetched {len(sites_df)} unique sites from Nova Corrente data")
                return sites_df
            else:
                logger.warning("Required columns not found in Nova Corrente CSV")
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"Error fetching Nova Corrente data: {str(e)}")
            return pd.DataFrame()
    
    def fetch_from_infrastructure_planning(self) -> pd.DataFrame:
        """
        Fetch infrastructure planning data with regional tower counts
        
        Returns:
            DataFrame with infrastructure planning data
        """
        logger.info("Fetching from infrastructure planning data...")
        
        project_root = Path(__file__).parent.parent.parent.parent.parent
        infra_csv = project_root / "data" / "raw" / "infrastructure_planning" / "infrastructure_planning_regional.csv"
        
        if not infra_csv.exists():
            logger.warning(f"Infrastructure planning CSV not found at {infra_csv}")
            return pd.DataFrame()
        
        try:
            df = pd.read_csv(infra_csv)
            
            # Get latest quarter data for each region
            latest_df = df.sort_values('date').groupby('region').last().reset_index()
            latest_df['data_source'] = 'Infrastructure Planning'
            
            logger.info(f"✓ Fetched infrastructure planning data for {len(latest_df)} regions")
            return latest_df
            
        except Exception as e:
            logger.error(f"Error fetching infrastructure planning data: {str(e)}")
            return pd.DataFrame()
    
    def fetch_from_warehouse_dimsite(self) -> pd.DataFrame:
        """
        Fetch site data from warehouse DimSite parquet files
        
        Returns:
            DataFrame with warehouse site dimension data
        """
        logger.info("Fetching from warehouse DimSite...")
        
        project_root = Path(__file__).parent.parent.parent.parent.parent
        warehouse_dir = project_root / "data" / "warehouse" / "gold"
        
        if not warehouse_dir.exists():
            logger.warning(f"Warehouse directory not found at {warehouse_dir}")
            return pd.DataFrame()
        
        # Find latest DimSite parquet file
        dimsite_files = list(warehouse_dir.glob("*/DimSite.parquet"))
        
        if not dimsite_files:
            logger.warning("No DimSite.parquet files found in warehouse")
            return pd.DataFrame()
        
        # Get most recent file
        latest_file = max(dimsite_files, key=lambda p: p.stat().st_mtime)
        
        try:
            df = pd.read_parquet(latest_file)
            df['data_source'] = 'Warehouse DimSite'
            
            logger.info(f"✓ Fetched {len(df)} sites from warehouse DimSite")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching warehouse DimSite data: {str(e)}")
            return pd.DataFrame()


def fetch_towers_command(states: Optional[List[str]] = None, save: bool = True) -> pd.DataFrame:
    """
    Command-line interface for fetching towers
    
    Example:
        df = fetch_towers_command(['SP', 'RJ'])
    """
    fetcher = DataFetcher()
    df = fetcher.fetch_all_towers(states)
    
    if save:
        fetcher.save_raw_data(df)
    
    return df


if __name__ == '__main__':
    # Example usage
    towers_df = fetch_towers_command(['BA', 'SP', 'RJ'])
    print(towers_df.head())
    print(f"\nTotal towers: {len(towers_df)}")
    print(f"\nStates coverage: {towers_df['state_code'].unique()}")
