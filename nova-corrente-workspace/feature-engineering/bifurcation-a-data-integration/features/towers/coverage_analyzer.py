"""
Coverage Gap Analyzer
Identifies coverage gaps and suggests new tower locations
"""

import logging
import pandas as pd
import numpy as np
from typing import List, Dict, Optional
from pathlib import Path

from spatial_index import SpatialIndex

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class CoverageAnalyzer:
    """Analyze coverage gaps and suggest improvements"""
    
    def __init__(self, nc_towers: pd.DataFrame, external_towers: Optional[pd.DataFrame] = None):
        """
        Initialize coverage analyzer
        
        Args:
            nc_towers: DataFrame with Nova Corrente tower data
            external_towers: Optional DataFrame with external tower data
        """
        self.nc_towers = nc_towers.copy()
        self.external_towers = external_towers.copy() if external_towers is not None else pd.DataFrame()
        
        # Build spatial indices
        self.nc_index = SpatialIndex(nc_towers) if not nc_towers.empty else None
        self.external_index = SpatialIndex(external_towers) if not external_towers.empty else None
    
    def identify_coverage_gaps(self, grid_resolution_km: float = 10, 
                              min_tower_distance_km: float = 20,
                              max_gap_distance_km: float = 50) -> pd.DataFrame:
        """
        Identify coverage gaps in Nova Corrente network
        
        Args:
            grid_resolution_km: Resolution of grid for gap detection
            min_tower_distance_km: Minimum distance to nearest tower to consider a gap
            max_gap_distance_km: Maximum distance to consider (ignore very remote areas)
            
        Returns:
            DataFrame with identified gaps
        """
        logger.info("Identifying coverage gaps...")
        
        if self.nc_index is None:
            logger.warning("No Nova Corrente towers available for gap analysis")
            return pd.DataFrame()
        
        gaps = self.nc_index.find_coverage_gaps(
            grid_resolution_km=grid_resolution_km,
            min_tower_distance_km=min_tower_distance_km
        )
        
        # Filter by max distance
        gaps_filtered = [
            gap for gap in gaps 
            if gap['nearest_tower_distance_km'] <= max_gap_distance_km
        ]
        
        df_gaps = pd.DataFrame(gaps_filtered)
        
        if not df_gaps.empty:
            # Add priority score (higher distance = higher priority)
            df_gaps['priority_score'] = df_gaps['nearest_tower_distance_km'] / max_gap_distance_km
            df_gaps['priority'] = pd.cut(
                df_gaps['priority_score'],
                bins=[0, 0.3, 0.6, 1.0],
                labels=['Low', 'Medium', 'High']
            )
        
        logger.info(f"✓ Identified {len(df_gaps)} coverage gaps")
        return df_gaps
    
    def calculate_coverage_density(self, region: Optional[str] = None, 
                                   radius_km: float = 10) -> Dict:
        """
        Calculate coverage density for a region or overall
        
        Args:
            region: Optional region name to filter by
            radius_km: Radius for density calculation
            
        Returns:
            Dictionary with density metrics
        """
        logger.info(f"Calculating coverage density (region: {region}, radius: {radius_km}km)...")
        
        towers = self.nc_towers.copy()
        
        if region and 'region' in towers.columns:
            towers = towers[towers['region'] == region]
        
        if towers.empty:
            return {
                'region': region,
                'tower_count': 0,
                'density_per_km2': 0,
                'coverage_radius_km': radius_km,
            }
        
        # Calculate bounding box
        min_lat = towers['latitude'].min()
        max_lat = towers['latitude'].max()
        min_lon = towers['longitude'].min()
        max_lon = towers['longitude'].max()
        
        # Approximate area
        lat_range = max_lat - min_lat
        lon_range = max_lon - min_lon
        
        # Convert to km (approximate)
        area_km2 = lat_range * 111.0 * lon_range * 111.0 * np.cos(np.radians((min_lat + max_lat) / 2))
        
        # Calculate density
        density = len(towers) / area_km2 if area_km2 > 0 else 0
        
        # Calculate average distance between towers
        if len(towers) > 1:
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
            distances = []
            for i, tower1 in towers.iterrows():
                for j, tower2 in towers.iterrows():
                    if i < j:
                        dist = geodesic(
                            (tower1['latitude'], tower1['longitude']),
                            (tower2['latitude'], tower2['longitude'])
                        ).kilometers
                        distances.append(dist)
            
            avg_distance = np.mean(distances) if distances else 0
        else:
            avg_distance = 0
        
        result = {
            'region': region or 'Overall',
            'tower_count': len(towers),
            'area_km2': area_km2,
            'density_per_km2': density,
            'avg_tower_distance_km': avg_distance,
            'coverage_radius_km': radius_km,
        }
        
        logger.info(f"✓ Density calculated: {density:.4f} towers/km²")
        return result
    
    def find_high_priority_areas(self, infrastructure_data: Optional[pd.DataFrame] = None) -> List[Dict]:
        """
        Find high-priority areas for new tower deployment
        
        Args:
            infrastructure_data: Optional DataFrame with infrastructure planning data
            
        Returns:
            List of high-priority area dictionaries
        """
        logger.info("Finding high-priority areas...")
        
        # Identify gaps
        gaps = self.identify_coverage_gaps()
        
        if gaps.empty:
            return []
        
        # Sort by priority
        high_priority_gaps = gaps[gaps['priority'] == 'High'].sort_values(
            'nearest_tower_distance_km', ascending=False
        )
        
        priority_areas = []
        
        for _, gap in high_priority_gaps.head(20).iterrows():  # Top 20 gaps
            area = {
                'latitude': gap['latitude'],
                'longitude': gap['longitude'],
                'priority': 'High',
                'nearest_tower_distance_km': gap['nearest_tower_distance_km'],
                'reason': 'Coverage gap identified',
            }
            
            # Enrich with infrastructure data if available
            if infrastructure_data is not None and not infrastructure_data.empty:
                # Find matching region
                # (simplified - in production, use spatial matching)
                area['infrastructure_context'] = 'Available'
            
            priority_areas.append(area)
        
        logger.info(f"✓ Identified {len(priority_areas)} high-priority areas")
        return priority_areas
    
    def suggest_new_locations(self, gaps: pd.DataFrame, constraints: Optional[Dict] = None) -> pd.DataFrame:
        """
        Suggest new tower locations based on coverage gaps
        
        Args:
            gaps: DataFrame with identified gaps
            constraints: Optional dictionary with constraints (min_distance, max_towers, etc.)
            
        Returns:
            DataFrame with suggested tower locations
        """
        logger.info("Suggesting new tower locations...")
        
        if gaps.empty:
            logger.warning("No gaps provided for location suggestions")
            return pd.DataFrame()
        
        constraints = constraints or {}
        min_distance_km = constraints.get('min_distance_km', 5)
        max_towers = constraints.get('max_towers', 100)
        
        suggestions = []
        
        # Sort gaps by priority
        gaps_sorted = gaps.sort_values('priority_score', ascending=False)
        
        for idx, gap in gaps_sorted.head(max_towers).iterrows():
            # Check if this location is too close to existing towers
            if self.nc_index:
                nearby = self.nc_index.find_towers_in_radius(
                    gap['latitude'],
                    gap['longitude'],
                    radius_km=min_distance_km
                )
                
                if len(nearby) > 0:
                    continue  # Skip if too close to existing tower
            
            suggestion = {
                'suggested_latitude': gap['latitude'],
                'suggested_longitude': gap['longitude'],
                'priority': gap.get('priority', 'Medium'),
                'priority_score': gap.get('priority_score', 0.5),
                'nearest_existing_tower_distance_km': gap.get('nearest_tower_distance_km', 0),
                'nearest_existing_tower_id': gap.get('nearest_tower_id', ''),
                'suggested_tower_id': f"SUGGESTED-{len(suggestions)+1:04d}",
                'reason': 'Coverage gap',
            }
            
            suggestions.append(suggestion)
        
        df_suggestions = pd.DataFrame(suggestions)
        
        logger.info(f"✓ Suggested {len(df_suggestions)} new tower locations")
        return df_suggestions
    
    def compare_with_external_coverage(self) -> Dict:
        """
        Compare Nova Corrente coverage with external tower data
        
        Returns:
            Dictionary with comparison metrics
        """
        logger.info("Comparing with external coverage...")
        
        if self.external_towers.empty:
            return {
                'external_towers_available': False,
                'message': 'No external tower data available for comparison'
            }
        
        # Calculate overlap
        if self.nc_index and self.external_index:
            # Sample external towers and check if they're near NC towers
            sample_size = min(1000, len(self.external_towers))
            external_sample = self.external_towers.sample(n=sample_size, random_state=42)
            
            matched_count = 0
            for _, ext_tower in external_sample.iterrows():
                lat = ext_tower.get('latitude')
                lon = ext_tower.get('longitude')
                
                if pd.notna(lat) and pd.notna(lon):
                    nearest = self.nc_index.find_nearest_tower(lat, lon)
                    if nearest and nearest.get('distance_km', float('inf')) <= 0.1:  # 100m
                        matched_count += 1
            
            overlap_pct = (matched_count / sample_size * 100) if sample_size > 0 else 0
            
            return {
                'external_towers_available': True,
                'external_tower_count': len(self.external_towers),
                'nc_tower_count': len(self.nc_towers),
                'sample_size': sample_size,
                'matched_count': matched_count,
                'overlap_percentage': overlap_pct,
                'coverage_gap_opportunity': 100 - overlap_pct,
            }
        
        return {
            'external_towers_available': True,
            'message': 'Comparison not possible - missing spatial indices'
        }


def main():
    """Example usage"""
    # Create sample data
    nc_towers = pd.DataFrame({
        'tower_id': [f'NC{i:04d}' for i in range(100)],
        'latitude': np.random.uniform(-23.0, -24.0, 100),
        'longitude': np.random.uniform(-46.0, -47.0, 100),
        'region': ['Southeast'] * 100,
    })
    
    analyzer = CoverageAnalyzer(nc_towers)
    
    # Find gaps
    gaps = analyzer.identify_coverage_gaps()
    print(f"Coverage gaps found: {len(gaps)}")
    
    # Calculate density
    density = analyzer.calculate_coverage_density()
    print(f"Coverage density: {density['density_per_km2']:.4f} towers/km²")
    
    # Suggest locations
    suggestions = analyzer.suggest_new_locations(gaps, constraints={'max_towers': 10})
    print(f"Suggested locations: {len(suggestions)}")


if __name__ == '__main__':
    main()

