"""
Visualizer Module
Creates maps and charts for tower data visualization
"""

import logging
import pandas as pd
import matplotlib.pyplot as plt
import folium
from folium.plugins import HeatMap, MarkerCluster
from pathlib import Path
from typing import Dict, Optional
from config import config

logger = logging.getLogger(__name__)


class TowerVisualizer:
    """Creates visualizations for tower data"""
    
    def __init__(self):
        self.config = config
        self.output_dir = self.config.OUTPUT_DIR / 'visualizations'
        self.output_dir.mkdir(exist_ok=True)
    
    def create_regional_maps(self, df: pd.DataFrame) -> Dict[str, Path]:
        """
        Create interactive maps for each region
        
        Args:
            df: Processed tower dataframe
        
        Returns:
            Dictionary mapping region names to file paths
        """
        logger.info("Creating regional maps...")
        
        maps_created = {}
        
        for region in self.config.BRAZILIAN_REGIONS.keys():
            region_data = df[df['region'] == region]
            
            if region_data.empty:
                logger.warning(f"No data for region: {region}")
                continue
            
            try:
                map_obj = self._create_region_map(region, region_data)
                filepath = self._save_map(map_obj, region)
                maps_created[region] = filepath
                logger.info(f"✓ Created map for {region}: {filepath}")
                
            except Exception as e:
                logger.error(f"Error creating map for {region}: {str(e)}")
        
        return maps_created
    
    def _create_region_map(self, region_name: str, data: pd.DataFrame) -> folium.Map:
        """Create an interactive map for a region"""
        
        # Calculate region center
        center_lat = data['latitude'].mean()
        center_lon = data['longitude'].mean()
        
        # Create base map
        map_obj = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=6,
            tiles='OpenStreetMap'
        )
        
        # Add marker cluster
        marker_cluster = MarkerCluster().add_to(map_obj)
        
        # Add markers for each tower
        for idx, row in data.iterrows():
            popup_text = f"""
            <b>{row['tower_id']}</b><br>
            State: {row['state_name']}<br>
            Municipality: {row.get('municipality', 'N/A')}<br>
            Operator: {row.get('operator', 'N/A')}<br>
            Latitude: {row['latitude']:.6f}<br>
            Longitude: {row['longitude']:.6f}
            """
            
            folium.Marker(
                location=[row['latitude'], row['longitude']],
                popup=folium.Popup(popup_text, max_width=300),
                tooltip=row['tower_id'],
                icon=folium.Icon(color='blue', icon='info-sign')
            ).add_to(marker_cluster)
        
        # Add heatmap layer
        heat_data = [[row['latitude'], row['longitude']] for idx, row in data.iterrows()]
        HeatMap(heat_data).add_to(map_obj)
        
        return map_obj
    
    def _save_map(self, map_obj: folium.Map, name: str) -> Path:
        """Save map to HTML file"""
        filepath = self.output_dir / f"map_{name.lower().replace(' ', '_')}.html"
        map_obj.save(str(filepath))
        return filepath
    
    def create_summary_charts(self, df: pd.DataFrame) -> Dict[str, Path]:
        """
        Create summary statistical charts
        
        Args:
            df: Processed tower dataframe
        
        Returns:
            Dictionary mapping chart names to file paths
        """
        logger.info("Creating summary charts...")
        
        charts_created = {}
        
        try:
            # Chart 1: Towers by state
            charts_created['towers_by_state'] = self._chart_towers_by_state(df)
            
            # Chart 2: Towers by region
            charts_created['towers_by_region'] = self._chart_towers_by_region(df)
            
            # Chart 3: Towers by operator
            if 'operator' in df.columns:
                charts_created['towers_by_operator'] = self._chart_towers_by_operator(df)
            
            # Chart 4: Geographic distribution
            charts_created['geographic_distribution'] = self._chart_geographic_dist(df)
            
            logger.info(f"✓ Created {len(charts_created)} charts")
            
        except Exception as e:
            logger.error(f"Error creating charts: {str(e)}")
        
        return charts_created
    
    def _chart_towers_by_state(self, df: pd.DataFrame) -> Path:
        """Create bar chart of towers by state"""
        plt.figure(figsize=(14, 6))
        
        state_counts = df['state_code'].value_counts().sort_values(ascending=False)
        state_counts.plot(kind='bar', color='steelblue')
        
        plt.title('Number of Towers by State', fontsize=14, fontweight='bold')
        plt.xlabel('State Code', fontsize=12)
        plt.ylabel('Tower Count', fontsize=12)
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        filepath = self.output_dir / 'chart_towers_by_state.png'
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"✓ Saved chart: {filepath}")
        return filepath
    
    def _chart_towers_by_region(self, df: pd.DataFrame) -> Path:
        """Create pie chart of towers by region"""
        plt.figure(figsize=(10, 8))
        
        region_counts = df['region'].value_counts()
        colors = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99', '#ff99cc']
        
        plt.pie(region_counts.values, labels=region_counts.index, autopct='%1.1f%%',
                colors=colors, startangle=90)
        
        plt.title('Tower Distribution by Region', fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        filepath = self.output_dir / 'chart_towers_by_region.png'
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"✓ Saved chart: {filepath}")
        return filepath
    
    def _chart_towers_by_operator(self, df: pd.DataFrame) -> Path:
        """Create bar chart of towers by operator"""
        plt.figure(figsize=(12, 6))
        
        operator_counts = df['operator'].value_counts()
        operator_counts.plot(kind='barh', color='coral')
        
        plt.title('Number of Towers by Operator', fontsize=14, fontweight='bold')
        plt.xlabel('Tower Count', fontsize=12)
        plt.ylabel('Operator', fontsize=12)
        plt.tight_layout()
        
        filepath = self.output_dir / 'chart_towers_by_operator.png'
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"✓ Saved chart: {filepath}")
        return filepath
    
    def _chart_geographic_dist(self, df: pd.DataFrame) -> Path:
        """Create scatter plot of geographic distribution"""
        plt.figure(figsize=(14, 10))
        
        # Create scatter plot colored by region
        regions = df['region'].unique()
        colors = ['red', 'blue', 'green', 'orange', 'purple']
        
        for region, color in zip(regions, colors):
            region_data = df[df['region'] == region]
            plt.scatter(region_data['longitude'], region_data['latitude'],
                       label=region, alpha=0.6, s=30, color=color)
        
        plt.title('Geographic Distribution of Towers in Brazil', fontsize=14, fontweight='bold')
        plt.xlabel('Longitude', fontsize=12)
        plt.ylabel('Latitude', fontsize=12)
        plt.legend(loc='best')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        filepath = self.output_dir / 'chart_geographic_distribution.png'
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"✓ Saved chart: {filepath}")
        return filepath
    
    def create_state_specific_map(self, df: pd.DataFrame, state_code: str) -> Path:
        """Create detailed map for a specific state"""
        state_data = df[df['state_code'] == state_code]
        
        if state_data.empty:
            logger.warning(f"No data found for state: {state_code}")
            return None
        
        state_name = self.config.STATE_NAMES.get(state_code, state_code)
        
        # Calculate state bounds
        center_lat = state_data['latitude'].mean()
        center_lon = state_data['longitude'].mean()
        
        # Create detailed map
        map_obj = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=7,
            tiles='OpenStreetMap'
        )
        
        # Add all towers
        for idx, row in state_data.iterrows():
            popup_text = f"""
            <b>{row['tower_id']}</b><br>
            {row.get('municipality', 'N/A')}<br>
            Operator: {row.get('operator', 'N/A')}<br>
            Height: {row.get('height_meters', 'N/A')}m
            """
            
            folium.CircleMarker(
                location=[row['latitude'], row['longitude']],
                popup=folium.Popup(popup_text, max_width=250),
                radius=5,
                color='blue',
                fill=True,
                fillColor='blue',
                fillOpacity=0.7
            ).add_to(map_obj)
        
        # Save map
        filepath = self.output_dir / f"map_state_{state_code}.html"
        map_obj.save(str(filepath))
        
        logger.info(f"✓ Created state map for {state_name}: {filepath}")
        return filepath


def create_regional_maps(df: pd.DataFrame) -> Dict[str, Path]:
    """Convenience function to create regional maps"""
    visualizer = TowerVisualizer()
    return visualizer.create_regional_maps(df)


def create_summary_charts(df: pd.DataFrame) -> Dict[str, Path]:
    """Convenience function to create summary charts"""
    visualizer = TowerVisualizer()
    return visualizer.create_summary_charts(df)


if __name__ == '__main__':
    import pandas as pd
    
    # Example usage
    logger.info("Visualizer module loaded successfully")
