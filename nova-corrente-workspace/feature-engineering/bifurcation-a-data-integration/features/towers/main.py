"""
Main Module - Orchestrates the complete tower data pipeline
"""

import logging
import argparse
from pathlib import Path
from datetime import datetime
import sys

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from config import config
from data_fetcher import DataFetcher, fetch_towers_command
from data_processor import DataProcessor, process_towers_command

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(config.LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class TowerReportPipeline:
    """Orchestrates the complete data pipeline"""
    
    def __init__(self):
        self.fetcher = DataFetcher()
        self.processor = DataProcessor()
        self.df_raw = None
        self.df_processed = None
    
    def run_full_pipeline(self, states=None, output_formats=None):
        """
        Run the complete pipeline: fetch -> process -> save
        
        Args:
            states: List of state codes to fetch (None = all states)
            output_formats: List of output formats (csv, geojson, excel, pdf)
        """
        logger.info("=" * 80)
        logger.info("NOVACORRENTE TOWER LOCATION REPORT - FULL PIPELINE")
        logger.info(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("=" * 80)
        
        try:
            # Step 1: Fetch data
            logger.info("\n[STEP 1/4] FETCHING DATA")
            logger.info("-" * 80)
            self.df_raw = self._fetch_stage(states)
            
            # Step 2: Process data
            logger.info("\n[STEP 2/4] PROCESSING DATA")
            logger.info("-" * 80)
            self.df_processed = self._process_stage()
            
            # Step 3: Generate reports
            logger.info("\n[STEP 3/4] GENERATING REPORTS")
            logger.info("-" * 80)
            self._generate_reports_stage(output_formats)
            
            # Step 4: Create visualizations
            logger.info("\n[STEP 4/4] CREATING VISUALIZATIONS")
            logger.info("-" * 80)
            self._visualize_stage()
            
            # Final summary
            self._print_summary()
            
            logger.info("\n" + "=" * 80)
            logger.info("PIPELINE COMPLETED SUCCESSFULLY!")
            logger.info(f"Ended: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            logger.info("=" * 80)
            
        except Exception as e:
            logger.error(f"Pipeline failed: {str(e)}", exc_info=True)
            raise
    
    def _fetch_stage(self, states=None):
        """Fetch stage"""
        logger.info("Fetching tower data from sources...")
        
        df = self.fetcher.fetch_all_towers(states)
        
        logger.info(f"✓ Fetched {len(df)} towers")
        logger.info(f"  States covered: {df['state_code'].nunique()}")
        logger.info(f"  Regions covered: {df['region'].nunique()}")
        
        # Save raw data
        self.fetcher.save_raw_data(df)
        
        return df
    
    def _process_stage(self):
        """Process stage"""
        logger.info("Processing tower data...")
        
        df = self.processor.process_data(self.df_raw)
        
        # Get statistics
        stats = self.processor.get_statistics()
        
        logger.info(f"✓ Processed {len(df)} towers")
        logger.info(f"  Total towers: {stats['total_towers']}")
        logger.info(f"  Coverage: {stats['coverage_states']} states, {stats['coverage_regions']} regions")
        
        # Save processed data
        saved_files = self.processor.save_processed_data(['csv', 'geojson'])
        logger.info(f"✓ Saved {len(saved_files)} output files")
        
        return df
    
    def _generate_reports_stage(self, output_formats=None):
        """Generate reports stage"""
        if output_formats is None:
            output_formats = config.OUTPUT_FORMATS
        
        logger.info(f"Generating reports in formats: {', '.join(output_formats)}")
        
        # Generate state-by-state reports
        states_data = self.processor.organize_by_state()
        logger.info(f"✓ Generated reports for {len(states_data)} states")
        
        # Generate region reports
        regions_data = self.processor.organize_by_region()
        logger.info(f"✓ Generated reports for {len(regions_data)} regions")
    
    def _visualize_stage(self):
        """Visualization stage"""
        logger.info("Creating visualizations...")
        
        try:
            from visualizer import create_regional_maps, create_summary_charts
            
            # Create maps
            create_regional_maps(self.df_processed)
            logger.info("✓ Regional maps created")
            
            # Create charts
            create_summary_charts(self.df_processed)
            logger.info("✓ Summary charts created")
            
        except ImportError:
            logger.warning("Visualizer module not available, skipping visualizations")
    
    def _print_summary(self):
        """Print pipeline summary"""
        logger.info("\n" + "=" * 80)
        logger.info("PIPELINE SUMMARY")
        logger.info("=" * 80)
        
        if self.df_processed is not None:
            stats = self.processor.get_statistics()
            
            logger.info(f"\nTowers by Region:")
            for region, count in sorted(stats['towers_by_region'].items()):
                logger.info(f"  {region:15} : {count:5} towers")
            
            logger.info(f"\nTop 5 States by Coverage:")
            for state, count in sorted(stats['towers_by_state'].items(), 
                                      key=lambda x: x[1], reverse=True)[:5]:
                state_name = config.STATE_NAMES.get(state, 'Unknown')
                logger.info(f"  {state} ({state_name:20}): {count:5} towers")


def main():
    """Command-line interface"""
    parser = argparse.ArgumentParser(
        description='NovaCorrente Tower Location Report Generator',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                           # Run full pipeline with all states
  python main.py --states SP RJ BA         # Fetch only specific states
  python main.py --mode fetch              # Only fetch data
  python main.py --mode process            # Only process data
  python main.py --format csv geojson      # Specify output formats
        """
    )
    
    parser.add_argument(
        '--mode',
        choices=['fetch', 'process', 'generate', 'visualize', 'full'],
        default='full',
        help='Pipeline mode to execute (default: full)'
    )
    
    parser.add_argument(
        '--states',
        nargs='+',
        help='State codes to fetch (e.g., SP RJ BA). Default: all states'
    )
    
    parser.add_argument(
        '--format',
        nargs='+',
        choices=['csv', 'geojson', 'excel', 'pdf'],
        default=['csv', 'geojson'],
        help='Output formats (default: csv geojson)'
    )
    
    parser.add_argument(
        '--loglevel',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Logging level (default: INFO)'
    )
    
    args = parser.parse_args()
    
    # Update log level
    logging.getLogger().setLevel(getattr(logging, args.loglevel))
    
    # Create pipeline
    pipeline = TowerReportPipeline()
    
    # Execute based on mode
    if args.mode == 'full':
        pipeline.run_full_pipeline(states=args.states, output_formats=args.format)
    elif args.mode == 'fetch':
        df = pipeline._fetch_stage(args.states)
        logger.info(f"Fetch complete: {len(df)} towers")
    elif args.mode == 'process':
        # Load raw data if available
        raw_files = list(config.RAW_DATA_DIR.glob('towers_raw_*.csv'))
        if raw_files:
            import pandas as pd
            df_raw = pd.read_csv(raw_files[-1])
            pipeline.df_raw = df_raw
            pipeline._process_stage()
        else:
            logger.error("No raw data found. Run with --mode fetch first.")
    elif args.mode == 'generate':
        pipeline._generate_reports_stage(args.format)
    elif args.mode == 'visualize':
        pipeline._visualize_stage()


if __name__ == '__main__':
    main()
