"""
Integration Examples
Shows how to integrate tower location system into other applications
"""

import logging
import pandas as pd
from pathlib import Path
from typing import Dict, List

logger = logging.getLogger(__name__)


# Example 1: Python Library Integration
def example_python_integration():
    """Example: Use as Python library"""
    from extract_tower_locations import TowerLocationExtractor
    from advanced_features import AdvancedAnalytics
    
    # Extract towers
    extractor = TowerLocationExtractor()
    towers_df = extractor.consolidate_all_locations()
    
    # Analyze
    analytics = AdvancedAnalytics(towers_df)
    insights = analytics.generate_insights_report()
    
    return towers_df, insights


# Example 2: API Integration
def example_api_integration():
    """Example: Use via REST API"""
    import requests
    
    # Start API server first: python scripts/api_endpoints.py
    
    # Get all towers
    response = requests.get('http://localhost:5000/api/towers?limit=100')
    towers = response.json()
    
    # Get specific tower
    response = requests.get('http://localhost:5000/api/towers/NCA-000001')
    tower = response.json()
    
    # Get analytics
    response = requests.get('http://localhost:5000/api/analytics')
    analytics = response.json()
    
    return towers, tower, analytics


# Example 3: Database Integration
def example_database_integration():
    """Example: Export to database"""
    from data_export_manager import AdvancedExportManager
    
    # Load data
    towers_df = pd.read_csv('data/outputs/tower_locations/enhanced_tower_inventory_*.csv')
    
    # Export to SQLite
    export_manager = AdvancedExportManager(towers_df, Path('data/outputs'))
    db_path = export_manager.export_to_sqlite('towers.db', table_name='towers')
    
    # Query from database
    import sqlite3
    conn = sqlite3.connect(db_path)
    query_df = pd.read_sql_query("SELECT * FROM towers WHERE region = 'Southeast'", conn)
    conn.close()
    
    return query_df


# Example 4: Batch Processing Integration
def example_batch_processing():
    """Example: Process large datasets in batches"""
    from batch_processor import BatchProcessor
    
    # Load large dataset
    towers_df = pd.read_csv('large_tower_file.csv')
    
    # Process in batches
    processor = BatchProcessor(batch_size=1000)
    
    def process_batch(batch):
        # Your processing logic here
        return batch
    
    processed_df = processor.process_in_batches(towers_df, process_batch)
    
    return processed_df


# Example 5: Real-time Monitoring Integration
def example_monitoring_integration():
    """Example: Integrate monitoring into your system"""
    from monitoring_dashboard import SystemMonitor
    from data_health_monitor import DataHealthMonitor
    
    # Setup monitors
    monitor = SystemMonitor(Path('data/outputs/monitoring'))
    health_monitor = DataHealthMonitor(Path('data/outputs'))
    
    # Record execution
    monitor.record_execution({
        'duration': 120.5,
        'towers_processed': 18000,
        'success': True,
    })
    
    # Check health
    health_report = health_monitor.generate_health_report(towers_df)
    
    return health_report


if __name__ == '__main__':
    print("Integration Examples:")
    print("1. Python Library Integration")
    print("2. API Integration")
    print("3. Database Integration")
    print("4. Batch Processing Integration")
    print("5. Monitoring Integration")
    print("\nSee code for implementation details")

