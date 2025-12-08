#!/usr/bin/env python
"""
Example Usage Script
Demonstrates different ways to use the tower location report generator
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import logging
import pandas as pd
from data_fetcher import DataFetcher, fetch_towers_command
from data_processor import DataProcessor, process_towers_command
from visualizer import TowerVisualizer
from config import config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def example_1_fetch_all_states():
    """Example 1: Fetch towers for all Brazilian states"""
    logger.info("\n" + "="*80)
    logger.info("EXAMPLE 1: Fetch towers for all states")
    logger.info("="*80)
    
    df = fetch_towers_command(states=None, save=True)
    
    logger.info(f"Total towers fetched: {len(df)}")
    logger.info(f"States: {df['state_code'].nunique()}")
    logger.info(f"\nSample data:\n{df.head()}")
    
    return df


def example_2_fetch_specific_states():
    """Example 2: Fetch towers for specific states"""
    logger.info("\n" + "="*80)
    logger.info("EXAMPLE 2: Fetch towers for specific states")
    logger.info("="*80)
    
    states = ['SP', 'RJ', 'BA', 'MG']  # São Paulo, Rio de Janeiro, Bahia, Minas Gerais
    df = fetch_towers_command(states=states, save=True)
    
    logger.info(f"Total towers fetched: {len(df)}")
    logger.info(f"States covered: {', '.join(df['state_code'].unique())}")
    logger.info(f"\nTowers per state:")
    for state in states:
        count = len(df[df['state_code'] == state])
        logger.info(f"  {state}: {count} towers")
    
    return df


def example_3_process_and_organize():
    """Example 3: Process and organize data by state/region"""
    logger.info("\n" + "="*80)
    logger.info("EXAMPLE 3: Process and organize data")
    logger.info("="*80)
    
    # Fetch data
    fetcher = DataFetcher()
    df_raw = fetcher.fetch_all_towers(['SP', 'RJ', 'BA'])
    
    # Process data
    processor = DataProcessor()
    df_processed = processor.process_data(df_raw)
    
    # Get statistics
    stats = processor.get_statistics()
    
    logger.info(f"\nProcessing Statistics:")
    logger.info(f"  Total towers: {stats['total_towers']}")
    logger.info(f"  States covered: {stats['coverage_states']}")
    logger.info(f"  Regions covered: {stats['coverage_regions']}")
    
    logger.info(f"\nTowers by region:")
    for region, count in sorted(stats['towers_by_region'].items()):
        logger.info(f"  {region}: {count} towers")
    
    return df_processed


def example_4_generate_reports():
    """Example 4: Generate reports in different formats"""
    logger.info("\n" + "="*80)
    logger.info("EXAMPLE 4: Generate reports in different formats")
    logger.info("="*80)
    
    # Fetch and process
    fetcher = DataFetcher()
    df_raw = fetcher.fetch_all_towers(['SP', 'RJ'])
    
    processor = DataProcessor()
    df_processed = processor.process_data(df_raw)
    
    # Save in multiple formats
    saved_files = processor.save_processed_data(['csv', 'geojson'])
    
    logger.info(f"Saved {len(saved_files)} files:")
    for filepath, format_type in saved_files.items():
        logger.info(f"  {format_type.upper()}: {filepath}")
    
    return df_processed


def example_5_organize_by_state():
    """Example 5: Organize and analyze data by state"""
    logger.info("\n" + "="*80)
    logger.info("EXAMPLE 5: Organize data by state")
    logger.info("="*80)
    
    fetcher = DataFetcher()
    df = fetcher.fetch_all_towers(['SP', 'RJ', 'BA'])
    
    processor = DataProcessor()
    df_processed = processor.process_data(df)
    
    # Organize by state
    states_data = processor.organize_by_state()
    
    logger.info(f"\nData organized for {len(states_data)} states:")
    for state, state_df in states_data.items():
        state_name = config.STATE_NAMES.get(state)
        logger.info(f"  {state} ({state_name}): {len(state_df)} towers")
    
    return states_data


def example_6_organize_by_region():
    """Example 6: Organize and analyze data by region"""
    logger.info("\n" + "="*80)
    logger.info("EXAMPLE 6: Organize data by region")
    logger.info("="*80)
    
    fetcher = DataFetcher()
    df = fetcher.fetch_all_towers(['SP', 'RJ', 'BA', 'RS', 'CE'])
    
    processor = DataProcessor()
    df_processed = processor.process_data(df)
    
    # Organize by region
    regions_data = processor.organize_by_region()
    
    logger.info(f"\nData organized by {len(regions_data)} regions:")
    for region, region_df in regions_data.items():
        percentage = (len(region_df) / len(df_processed)) * 100
        logger.info(f"  {region:15}: {len(region_df):5} towers ({percentage:5.1f}%)")
    
    return regions_data


def example_7_create_visualizations():
    """Example 7: Create interactive maps and charts"""
    logger.info("\n" + "="*80)
    logger.info("EXAMPLE 7: Create visualizations")
    logger.info("="*80)
    
    # Fetch and process
    fetcher = DataFetcher()
    df_raw = fetcher.fetch_all_towers(['SP', 'RJ', 'BA'])
    
    processor = DataProcessor()
    df_processed = processor.process_data(df_raw)
    
    # Create visualizations
    visualizer = TowerVisualizer()
    
    # Regional maps
    maps = visualizer.create_regional_maps(df_processed)
    logger.info(f"Created {len(maps)} regional maps:")
    for region, filepath in maps.items():
        logger.info(f"  {region}: {filepath}")
    
    # Summary charts
    charts = visualizer.create_summary_charts(df_processed)
    logger.info(f"\nCreated {len(charts)} summary charts:")
    for chart_name, filepath in charts.items():
        logger.info(f"  {chart_name}: {filepath}")
    
    return maps, charts


def example_8_custom_analysis():
    """Example 8: Perform custom analysis on the data"""
    logger.info("\n" + "="*80)
    logger.info("EXAMPLE 8: Custom data analysis")
    logger.info("="*80)
    
    # Fetch and process
    fetcher = DataFetcher()
    df_raw = fetcher.fetch_all_towers(['SP', 'RJ', 'BA', 'MG'])
    
    processor = DataProcessor()
    df_processed = processor.process_data(df_raw)
    
    # Analysis 1: Find most covered municipalities
    logger.info("\nTop 10 Municipalities by Tower Count:")
    top_municipalities = df_processed['municipality'].value_counts().head(10)
    for municipality, count in top_municipalities.items():
        logger.info(f"  {municipality}: {count} towers")
    
    # Analysis 2: Operator distribution
    logger.info("\nOperator Distribution:")
    operator_dist = df_processed['operator'].value_counts()
    for operator, count in operator_dist.items():
        percentage = (count / len(df_processed)) * 100
        logger.info(f"  {operator}: {count} towers ({percentage:.1f}%)")
    
    # Analysis 3: Geographic statistics
    logger.info("\nGeographic Statistics:")
    logger.info(f"  Latitude range: {df_processed['latitude'].min():.2f} to {df_processed['latitude'].max():.2f}")
    logger.info(f"  Longitude range: {df_processed['longitude'].min():.2f} to {df_processed['longitude'].max():.2f}")
    logger.info(f"  Center point: {df_processed['latitude'].mean():.2f}, {df_processed['longitude'].mean():.2f}")
    
    return df_processed


def example_9_export_to_different_formats():
    """Example 9: Export data to different formats"""
    logger.info("\n" + "="*80)
    logger.info("EXAMPLE 9: Export to different formats")
    logger.info("="*80)
    
    # Fetch and process
    fetcher = DataFetcher()
    df_raw = fetcher.fetch_all_towers(['SP'])
    
    processor = DataProcessor()
    df_processed = processor.process_data(df_raw)
    
    # Export to CSV
    csv_path = config.OUTPUT_DIR / 'example_sp_towers.csv'
    df_processed.to_csv(csv_path, index=False)
    logger.info(f"✓ Exported to CSV: {csv_path}")
    
    # Export to Excel
    try:
        excel_path = config.OUTPUT_DIR / 'example_sp_towers.xlsx'
        df_processed.to_excel(excel_path, index=False)
        logger.info(f"✓ Exported to Excel: {excel_path}")
    except Exception as e:
        logger.warning(f"Excel export skipped: {str(e)}")
    
    # Export to JSON
    json_path = config.OUTPUT_DIR / 'example_sp_towers.json'
    df_processed.to_json(json_path, orient='records', indent=2)
    logger.info(f"✓ Exported to JSON: {json_path}")
    
    return df_processed


def main():
    """Run all examples"""
    logger.info("\n" + "🗺️ "*40)
    logger.info("NOVACORRENTE TOWER LOCATION REPORT - EXAMPLES")
    logger.info("🗺️ "*40)
    
    examples = [
        ("Fetch all states", example_1_fetch_all_states),
        ("Fetch specific states", example_2_fetch_specific_states),
        ("Process and organize", example_3_process_and_organize),
        ("Generate reports", example_4_generate_reports),
        ("Organize by state", example_5_organize_by_state),
        ("Organize by region", example_6_organize_by_region),
        ("Create visualizations", example_7_create_visualizations),
        ("Custom analysis", example_8_custom_analysis),
        ("Export formats", example_9_export_to_different_formats),
    ]
    
    logger.info("\nAvailable examples:")
    for i, (name, func) in enumerate(examples, 1):
        logger.info(f"  {i}. {name}")
    
    # Run specific example or all
    choice = input("\nEnter example number (1-9) or 'all' to run all examples: ").strip().lower()
    
    if choice == 'all':
        for name, func in examples:
            try:
                func()
            except Exception as e:
                logger.error(f"Error in {name}: {str(e)}")
    elif choice.isdigit() and 1 <= int(choice) <= len(examples):
        idx = int(choice) - 1
        examples[idx][1]()
    else:
        logger.error("Invalid choice")


if __name__ == '__main__':
    main()
