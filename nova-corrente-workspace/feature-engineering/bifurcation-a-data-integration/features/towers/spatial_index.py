"""
Spatial Index for Efficient Tower Location Matching
Uses R-tree for fast spatial queries and nearest neighbor searches
"""

import logging
import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Tuple

# Optional geopy import
try:
    from geopy.distance import geodesic
    GEOPY_AVAILABLE = True
except ImportError:
    GEOPY_AVAILABLE = False
    logging.warning("geopy not available - using approximate distance calculations")
    
    def geodesic(point1, point2):
        """Fallback distance calculation when geopy is not available"""
        lat1, lon1 = point1
        lat2, lon2 = point2
        # Haversine formula approximation
        R = 6371  # Earth radius in km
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

# Optional R-tree import
try:
    from rtree import index
    RTREE_AVAILABLE = True
except ImportError:
    RTREE_AVAILABLE = False
    logging.warning("rtree not available - using fallback distance calculations")

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class SpatialIndex:
    """R-tree based spatial index for tower location matching"""
    
    def __init__(self, towers: pd.DataFrame):
        """
        Initialize spatial index with tower data
        
        Args:
            towers: DataFrame with tower data including 'latitude' and 'longitude' columns
        """
        self.towers = towers.copy()
        self.idx = None
        self.tower_ids = []
        
        if RTREE_AVAILABLE and not towers.empty:
            self._build_rtree_index()
        else:
            logger.warning("R-tree not available or empty data - using fallback methods")
    
    def _build_rtree_index(self):
        """Build R-tree spatial index"""
        logger.info("Building R-tree spatial index...")
        
        # Create R-tree index
        p = index.Property()
        p.dimension = 2  # 2D (lat, lon)
        self.idx = index.Index(properties=p)
        
        # Insert towers into index
        for i, (_, tower) in enumerate(self.towers.iterrows()):
            lat = tower.get('latitude')
            lon = tower.get('longitude')
            
            if pd.notna(lat) and pd.notna(lon):
                # R-tree uses (minx, miny, maxx, maxy) bounding box
                # For points, use same coordinates for min/max
                self.idx.insert(i, (lon, lat, lon, lat))
                self.tower_ids.append(i)
        
        logger.info(f"✓ Built R-tree index with {len(self.tower_ids)} towers")
    
    def find_towers_in_radius(self, lat: float, lon: float, radius_km: float) -> List[Dict]:
        """
        Find all towers within a specified radius
        
        Args:
            lat: Latitude of center point
            lon: Longitude of center point
            radius_km: Search radius in kilometers
            
        Returns:
            List of tower dictionaries within radius
        """
        if self.idx is None:
            return self._find_towers_in_radius_fallback(lat, lon, radius_km)
        
        # Convert radius to approximate degrees (1 degree ≈ 111 km)
        radius_deg = radius_km / 111.0
        
        # Create bounding box
        min_lon = lon - radius_deg
        max_lon = lon + radius_deg
        min_lat = lat - radius_deg
        max_lat = lat + radius_deg
        
        # Query R-tree
        candidate_indices = list(self.idx.intersection((min_lon, min_lat, max_lon, max_lat)))
        
        # Filter by actual distance (more accurate than bounding box)
        towers_in_radius = []
        for idx in candidate_indices:
            tower = self.towers.iloc[idx]
            tower_lat = tower.get('latitude')
            tower_lon = tower.get('longitude')
            
            if pd.notna(tower_lat) and pd.notna(tower_lon):
                distance_km = geodesic((lat, lon), (tower_lat, tower_lon)).kilometers
                
                if distance_km <= radius_km:
                    tower_dict = tower.to_dict()
                    tower_dict['distance_km'] = distance_km
                    towers_in_radius.append(tower_dict)
        
        return towers_in_radius
    
    def _find_towers_in_radius_fallback(self, lat: float, lon: float, radius_km: float) -> List[Dict]:
        """Fallback method when R-tree is not available"""
        towers_in_radius = []
        
        for _, tower in self.towers.iterrows():
            tower_lat = tower.get('latitude')
            tower_lon = tower.get('longitude')
            
            if pd.notna(tower_lat) and pd.notna(tower_lon):
                distance_km = geodesic((lat, lon), (tower_lat, tower_lon)).kilometers
                
                if distance_km <= radius_km:
                    tower_dict = tower.to_dict()
                    tower_dict['distance_km'] = distance_km
                    towers_in_radius.append(tower_dict)
        
        return towers_in_radius
    
    def find_nearest_tower(self, lat: float, lon: float) -> Optional[Dict]:
        """
        Find the nearest tower to a given point
        
        Args:
            lat: Latitude
            lon: Longitude
            
        Returns:
            Dictionary with nearest tower data and distance, or None
        """
        if self.towers.empty:
            return None
        
        min_distance = float('inf')
        nearest_tower = None
        
        for _, tower in self.towers.iterrows():
            tower_lat = tower.get('latitude')
            tower_lon = tower.get('longitude')
            
            if pd.notna(tower_lat) and pd.notna(tower_lon):
                distance_km = geodesic((lat, lon), (tower_lat, tower_lon)).kilometers
                
                if distance_km < min_distance:
                    min_distance = distance_km
                    nearest_tower = tower.to_dict()
                    nearest_tower['distance_km'] = min_distance
        
        return nearest_tower
    
    def match_external_towers(self, external_df: pd.DataFrame, max_distance_m: float = 100) -> pd.DataFrame:
        """
        Match external towers to indexed towers based on coordinates
        
        Args:
            external_df: DataFrame with external tower data (must have 'latitude' and 'longitude')
            max_distance_m: Maximum distance in meters for matching
            
        Returns:
            DataFrame with matched towers and distances
        """
        logger.info(f"Matching {len(external_df)} external towers (max distance: {max_distance_m}m)...")
        
        max_distance_km = max_distance_m / 1000.0
        matched = []
        
        for _, ext_tower in external_df.iterrows():
            ext_lat = ext_tower.get('latitude')
            ext_lon = ext_tower.get('longitude')
            
            if pd.isna(ext_lat) or pd.isna(ext_lon):
                continue
            
            # Find nearest tower
            nearest = self.find_nearest_tower(ext_lat, ext_lon)
            
            if nearest and nearest.get('distance_km', float('inf')) <= max_distance_km:
                match = {
                    **ext_tower.to_dict(),
                    'matched_tower_id': nearest.get('tower_id'),
                    'matched_latitude': nearest.get('latitude'),
                    'matched_longitude': nearest.get('longitude'),
                    'match_distance_m': nearest.get('distance_km', 0) * 1000,
                    'matched': True,
                }
                matched.append(match)
            else:
                # No match found
                match = {
                    **ext_tower.to_dict(),
                    'matched': False,
                    'match_distance_m': None,
                }
                matched.append(match)
        
        df_matched = pd.DataFrame(matched)
        
        matched_count = df_matched['matched'].sum() if 'matched' in df_matched.columns else 0
        logger.info(f"✓ Matched {matched_count}/{len(df_matched)} external towers")
        
        return df_matched
    
    def get_tower_density(self, lat: float, lon: float, radius_km: float = 10) -> Dict:
        """
        Calculate tower density around a point
        
        Args:
            lat: Latitude
            lon: Longitude
            radius_km: Radius for density calculation
            
        Returns:
            Dictionary with density metrics
        """
        towers_in_radius = self.find_towers_in_radius(lat, lon, radius_km)
        
        area_km2 = np.pi * (radius_km ** 2)
        density = len(towers_in_radius) / area_km2 if area_km2 > 0 else 0
        
        return {
            'tower_count': len(towers_in_radius),
            'radius_km': radius_km,
            'area_km2': area_km2,
            'density_per_km2': density,
            'towers': towers_in_radius
        }
    
    def find_coverage_gaps(self, grid_resolution_km: float = 10, min_tower_distance_km: float = 20) -> List[Dict]:
        """
        Find areas with low tower coverage (gaps)
        
        Args:
            grid_resolution_km: Resolution of grid for gap detection
            min_tower_distance_km: Minimum distance to nearest tower to consider a gap
            
        Returns:
            List of gap locations
        """
        if self.towers.empty:
            return []
        
        logger.info(f"Finding coverage gaps (grid: {grid_resolution_km}km, min distance: {min_tower_distance_km}km)...")
        
        # Limit processing for large datasets to avoid timeout
        max_towers_to_check = 10000
        towers_to_check = self.towers.head(max_towers_to_check) if len(self.towers) > max_towers_to_check else self.towers
        
        # Get bounding box of towers
        min_lat = towers_to_check['latitude'].min()
        max_lat = towers_to_check['latitude'].max()
        min_lon = towers_to_check['longitude'].min()
        max_lon = towers_to_check['longitude'].max()
        
        gaps = []
        
        # Create grid with larger resolution for faster processing
        lat_step = grid_resolution_km / 111.0  # Approximate degrees
        lon_step = grid_resolution_km / (111.0 * np.cos(np.radians((min_lat + max_lat) / 2)))
        
        # Limit grid points to avoid timeout
        max_grid_points = 500
        total_points = int((max_lat - min_lat) / lat_step) * int((max_lon - min_lon) / lon_step)
        
        if total_points > max_grid_points:
            # Increase step size to reduce grid points
            scale_factor = np.sqrt(total_points / max_grid_points)
            lat_step *= scale_factor
            lon_step *= scale_factor
            logger.info(f"Reducing grid resolution to {grid_resolution_km * scale_factor:.1f}km for faster processing")
        
        current_lat = min_lat
        point_count = 0
        while current_lat <= max_lat and point_count < max_grid_points:
            current_lon = min_lon
            while current_lon <= max_lon and point_count < max_grid_points:
                # Find nearest tower
                nearest = self.find_nearest_tower(current_lat, current_lon)
                
                if nearest:
                    distance_km = nearest.get('distance_km', float('inf'))
                    
                    if distance_km >= min_tower_distance_km:
                        gaps.append({
                            'latitude': current_lat,
                            'longitude': current_lon,
                            'nearest_tower_distance_km': distance_km,
                            'nearest_tower_id': nearest.get('tower_id'),
                        })
                
                current_lon += lon_step
                point_count += 1
            current_lat += lat_step
        
        logger.info(f"✓ Found {len(gaps)} coverage gaps (checked {point_count} grid points)")
        return gaps


def main():
    """Example usage"""
    # Create sample tower data
    sample_towers = pd.DataFrame({
        'tower_id': [f'T{i:03d}' for i in range(100)],
        'latitude': np.random.uniform(-23.0, -24.0, 100),
        'longitude': np.random.uniform(-46.0, -47.0, 100),
    })
    
    # Create spatial index
    spatial_idx = SpatialIndex(sample_towers)
    
    # Find towers in radius
    towers_nearby = spatial_idx.find_towers_in_radius(-23.5, -46.5, radius_km=10)
    print(f"Towers within 10km: {len(towers_nearby)}")
    
    # Find nearest tower
    nearest = spatial_idx.find_nearest_tower(-23.6, -46.6)
    print(f"Nearest tower: {nearest.get('tower_id')} ({nearest.get('distance_km'):.2f}km away)")
    
    # Get density
    density = spatial_idx.get_tower_density(-23.5, -46.5, radius_km=10)
    print(f"Tower density: {density['density_per_km2']:.2f} towers/km²")


if __name__ == '__main__':
    main()

