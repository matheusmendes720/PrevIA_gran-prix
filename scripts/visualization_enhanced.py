"""
Enhanced Visualization for Tower Locations
Creates interactive maps, charts, and dashboards
"""

import logging
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

# Optional imports
try:
    import folium
    from folium.plugins import HeatMap, MarkerCluster
    FOLIUM_AVAILABLE = True
except ImportError:
    FOLIUM_AVAILABLE = False
    logger.warning("folium not available - map generation will be limited")

try:
    import matplotlib.pyplot as plt
    import seaborn as sns
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    logger.warning("matplotlib/seaborn not available - chart generation will be limited")


class EnhancedVisualizer:
    """Enhanced visualization for tower data"""
    
    def __init__(self, towers_df: pd.DataFrame, output_dir: Path):
        self.df = towers_df
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def create_interactive_map(self, filename: str = "tower_map.html") -> Path:
        """Create interactive Folium map"""
        if not FOLIUM_AVAILABLE:
            logger.warning("Folium not available - skipping map generation")
            return None
        
        logger.info("Creating interactive map...")
        
        # Center map on Brazil
        m = folium.Map(
            location=[-15, -50],
            zoom_start=5,
            tiles='OpenStreetMap'
        )
        
        # Add tower markers
        valid_towers = self.df[
            self.df['latitude'].notna() & 
            self.df['longitude'].notna()
        ].head(1000)  # Limit for performance
        
        marker_cluster = MarkerCluster().add_to(m)
        
        for _, tower in valid_towers.iterrows():
            popup_html = f"""
            <b>Tower ID:</b> {tower.get('tower_id', 'N/A')}<br>
            <b>Zone:</b> {tower.get('maintenance_zone', 'N/A')}<br>
            <b>Region:</b> {tower.get('region', 'N/A')}<br>
            <b>State:</b> {tower.get('state_code', 'N/A')}<br>
            <b>Status:</b> {tower.get('status', 'N/A')}<br>
            <b>Priority:</b> {tower.get('priority', 'N/A')}
            """
            
            folium.Marker(
                location=[tower['latitude'], tower['longitude']],
                popup=folium.Popup(popup_html, max_width=300),
                tooltip=tower.get('tower_id', 'Tower'),
            ).add_to(marker_cluster)
        
        # Add heatmap layer
        heat_data = [[row['latitude'], row['longitude']] 
                     for _, row in valid_towers.iterrows()]
        HeatMap(heat_data).add_to(m)
        
        filepath = self.output_dir / filename
        m.save(str(filepath))
        
        logger.info(f"✓ Interactive map saved: {filepath}")
        return filepath
    
    def create_regional_maps(self) -> Dict[str, Path]:
        """Create separate maps for each region"""
        if not FOLIUM_AVAILABLE:
            return {}
        
        logger.info("Creating regional maps...")
        
        maps = {}
        
        if 'region' in self.df.columns:
            for region in self.df['region'].unique():
                region_df = self.df[self.df['region'] == region]
                
                if region_df.empty:
                    continue
                
                # Center on region
                center_lat = region_df['latitude'].mean()
                center_lon = region_df['longitude'].mean()
                
                m = folium.Map(
                    location=[center_lat, center_lon],
                    zoom_start=7,
                    tiles='OpenStreetMap'
                )
                
                # Add markers
                for _, tower in region_df.head(500).iterrows():
                    if pd.notna(tower['latitude']) and pd.notna(tower['longitude']):
                        folium.Marker(
                            location=[tower['latitude'], tower['longitude']],
                            popup=f"Tower: {tower.get('tower_id', 'N/A')}",
                        ).add_to(m)
                
                filename = f"map_region_{region.lower().replace(' ', '_')}.html"
                filepath = self.output_dir / filename
                m.save(str(filepath))
                maps[region] = filepath
        
        logger.info(f"✓ Created {len(maps)} regional maps")
        return maps
    
    def create_statistical_charts(self) -> Dict[str, Path]:
        """Create statistical charts"""
        if not MATPLOTLIB_AVAILABLE:
            logger.warning("Matplotlib not available - skipping charts")
            return {}
        
        logger.info("Creating statistical charts...")
        
        charts = {}
        
        # Set style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (12, 6)
        
        # Chart 1: Towers by Region
        if 'region' in self.df.columns:
            fig, ax = plt.subplots()
            region_counts = self.df['region'].value_counts()
            region_counts.plot(kind='bar', ax=ax, color='steelblue')
            ax.set_title('Tower Distribution by Region')
            ax.set_xlabel('Region')
            ax.set_ylabel('Number of Towers')
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            
            filepath = self.output_dir / "chart_towers_by_region.png"
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            plt.close()
            charts['towers_by_region'] = filepath
        
        # Chart 2: Towers by State
        if 'state_code' in self.df.columns:
            fig, ax = plt.subplots()
            state_counts = self.df['state_code'].value_counts().head(15)
            state_counts.plot(kind='barh', ax=ax, color='coral')
            ax.set_title('Top 15 States by Tower Count')
            ax.set_xlabel('Number of Towers')
            ax.set_ylabel('State')
            plt.tight_layout()
            
            filepath = self.output_dir / "chart_towers_by_state.png"
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            plt.close()
            charts['towers_by_state'] = filepath
        
        # Chart 3: Status Distribution
        if 'status' in self.df.columns:
            fig, ax = plt.subplots()
            status_counts = self.df['status'].value_counts()
            status_counts.plot(kind='pie', ax=ax, autopct='%1.1f%%')
            ax.set_title('Tower Status Distribution')
            ax.set_ylabel('')
            plt.tight_layout()
            
            filepath = self.output_dir / "chart_status_distribution.png"
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            plt.close()
            charts['status_distribution'] = filepath
        
        logger.info(f"✓ Created {len(charts)} statistical charts")
        return charts
    
    def create_dashboard_html(self, maps: Dict, charts: Dict) -> Path:
        """Create comprehensive HTML dashboard"""
        logger.info("Creating HTML dashboard...")
        
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Tower Location System Dashboard</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .dashboard {{ max-width: 1400px; margin: 0 auto; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                  color: white; padding: 30px; border-radius: 10px; margin-bottom: 20px; }}
        .section {{ background: white; padding: 20px; margin: 20px 0; border-radius: 8px; 
                   box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .map-container {{ margin: 20px 0; }}
        .chart-container {{ text-align: center; margin: 20px 0; }}
        .chart-container img {{ max-width: 100%; height: auto; border-radius: 8px; }}
        h1 {{ margin: 0; }}
        h2 {{ color: #333; border-bottom: 2px solid #667eea; padding-bottom: 10px; }}
        iframe {{ width: 100%; height: 600px; border: none; border-radius: 8px; }}
    </style>
</head>
<body>
    <div class="dashboard">
        <div class="header">
            <h1>🏗️ Nova Corrente Tower Location System</h1>
            <p>Comprehensive Dashboard - Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="section">
            <h2>📊 System Statistics</h2>
            <p><strong>Total Towers:</strong> {len(self.df):,}</p>
            <p><strong>Regions:</strong> {self.df['region'].nunique() if 'region' in self.df.columns else 'N/A'}</p>
            <p><strong>States:</strong> {self.df['state_code'].nunique() if 'state_code' in self.df.columns else 'N/A'}</p>
            <p><strong>Zones:</strong> {self.df['maintenance_zone'].nunique() if 'maintenance_zone' in self.df.columns else 'N/A'}</p>
        </div>
        
        <div class="section">
            <h2>🗺️ Interactive Maps</h2>
        """
        
        # Add main map
        main_map = self.output_dir / "tower_map.html"
        if main_map.exists():
            html += f"""
            <div class="map-container">
                <h3>Complete Tower Map</h3>
                <iframe src="{main_map.name}"></iframe>
            </div>
            """
        
        # Add regional maps
        for region, map_path in maps.items():
            html += f"""
            <div class="map-container">
                <h3>{region} Region</h3>
                <iframe src="{map_path.name}"></iframe>
            </div>
            """
        
        html += """
        </div>
        
        <div class="section">
            <h2>📈 Statistical Charts</h2>
        """
        
        # Add charts
        for chart_name, chart_path in charts.items():
            html += f"""
            <div class="chart-container">
                <h3>{chart_name.replace('_', ' ').title()}</h3>
                <img src="{chart_path.name}" alt="{chart_name}">
            </div>
            """
        
        html += """
        </div>
    </div>
</body>
</html>
        """
        
        filepath = self.output_dir / "comprehensive_dashboard.html"
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html)
        
        logger.info(f"✓ Dashboard HTML saved: {filepath}")
        return filepath

