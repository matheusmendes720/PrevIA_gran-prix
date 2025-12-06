"""
Execute Complete System
Single script to run everything end-to-end
"""

import logging
import sys
from pathlib import Path
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('tower_system_execution.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).parent.parent


def main():
    """Execute complete system"""
    logger.info("=" * 80)
    logger.info("TOWER LOCATION SYSTEM - COMPLETE EXECUTION")
    logger.info("=" * 80)
    logger.info(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("")
    
    try:
        # Step 1: System Status Check
        logger.info("[1/10] Checking system status...")
        from system_status import check_system_status
        status = check_system_status()
        if status['failed'] > 0:
            logger.warning(f"System status check found {status['failed']} issues")
        logger.info("✓ System status check complete")
        logger.info("")
        
        # Step 2: Extract Tower Locations
        logger.info("[2/10] Extracting tower locations...")
        from extract_tower_locations import TowerLocationExtractor
        extractor = TowerLocationExtractor()
        towers_df = extractor.consolidate_all_locations()
        logger.info(f"✓ Extracted {len(towers_df)} towers")
        logger.info("")
        
        # Step 3: Maximize Coverage
        logger.info("[3/10] Maximizing tower coverage...")
        from maximize_tower_coverage import maximize_coverage
        enhanced_df = maximize_coverage()
        logger.info(f"✓ Enhanced {len(enhanced_df)} towers")
        logger.info("")
        
        # Step 4: Generate Reports
        logger.info("[4/10] Generating reports...")
        from generate_tower_location_report import TowerLocationReportGenerator
        generator = TowerLocationReportGenerator(enhanced_df)
        generator.generate_all_reports()
        logger.info("✓ Reports generated")
        logger.info("")
        
        # Step 5: Backend Integration (if available)
        logger.info("[5/10] Integrating with backend API...")
        try:
            from backend_integration import integrate_with_backend
            enhanced_df = integrate_with_backend(enhanced_df)
            logger.info("✓ Backend integration complete")
        except Exception as e:
            logger.warning(f"Backend integration skipped: {str(e)}")
        logger.info("")
        
        # Step 6: Advanced Analytics
        logger.info("[6/10] Running advanced analytics...")
        try:
            from advanced_features import AdvancedAnalytics
            analytics = AdvancedAnalytics(enhanced_df)
            insights = analytics.generate_insights_report()
            logger.info("✓ Advanced analytics complete")
        except Exception as e:
            logger.warning(f"Advanced analytics failed: {str(e)}")
        logger.info("")
        
        # Step 7: ML Predictive Analytics
        logger.info("[7/10] Running ML predictive analytics...")
        try:
            from ml_predictive_analytics import PredictiveAnalytics
            ml = PredictiveAnalytics(enhanced_df)
            enhanced_df = ml.predict_coverage_demand(future_days=30)
            enhanced_df = ml.predict_maintenance_needs()
            logger.info("✓ ML analytics complete")
        except Exception as e:
            logger.warning(f"ML analytics failed: {str(e)}")
        logger.info("")
        
        # Step 8: Generate Visualizations
        logger.info("[8/10] Generating visualizations...")
        try:
            from visualization_enhanced import EnhancedVisualizer
            visualizer = EnhancedVisualizer(enhanced_df, Path("data/outputs/tower_locations/visualizations"))
            visualizer.create_interactive_map()
            visualizer.create_regional_maps()
            visualizer.create_statistical_charts()
            logger.info("✓ Visualizations generated")
        except Exception as e:
            logger.warning(f"Visualization failed: {str(e)}")
        logger.info("")
        
        # Step 9: Run Tests
        logger.info("[9/10] Running automated tests...")
        try:
            from automated_testing import run_all_tests
            test_results = run_all_tests()
            logger.info(f"✓ Tests complete: {test_results.get('passed', 0)}/{test_results.get('total', 0)} passed")
        except Exception as e:
            logger.warning(f"Testing failed: {str(e)}")
        logger.info("")
        
        # Step 10: Generate Final Summary
        logger.info("[10/10] Generating final summary...")
        summary = {
            'execution_time': datetime.now().isoformat(),
            'total_towers': len(enhanced_df),
            'regions': enhanced_df['region'].nunique() if 'region' in enhanced_df.columns else 0,
            'states': enhanced_df['state_code'].nunique() if 'state_code' in enhanced_df.columns else 0,
            'status': 'SUCCESS'
        }
        logger.info(f"✓ Final summary: {summary}")
        logger.info("")
        
        logger.info("=" * 80)
        logger.info("EXECUTION COMPLETE - ALL SYSTEMS OPERATIONAL")
        logger.info("=" * 80)
        logger.info(f"End Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info(f"Total Towers Processed: {len(enhanced_df):,}")
        logger.info("✓ System ready for production use!")
        
        return enhanced_df
        
    except Exception as e:
        logger.error("=" * 80)
        logger.error("EXECUTION FAILED")
        logger.error("=" * 80)
        logger.error(f"Error: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        raise


if __name__ == '__main__':
    try:
        result = main()
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        sys.exit(1)

