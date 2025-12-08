"""
Complete System Runner
Runs all components: extraction, processing, testing, benchmarking, and deployment
"""

import logging
import sys
from pathlib import Path
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).parent.parent


def run_complete_system(run_tests: bool = True, run_benchmark: bool = True, 
                       setup_deployment: bool = True):
    """
    Run complete tower location system with all features
    
    Args:
        run_tests: Run automated tests
        run_benchmark: Run performance benchmarks
        setup_deployment: Setup deployment automation
    """
    logger.info("=" * 80)
    logger.info("NOVA CORRENTE TOWER LOCATION SYSTEM - COMPLETE RUN")
    logger.info("=" * 80)
    logger.info(f"Started: {datetime.now().isoformat()}")
    
    results = {
        'start_time': datetime.now().isoformat(),
        'components': {}
    }
    
    # Step 1: Run main pipeline
    logger.info("\n" + "=" * 80)
    logger.info("STEP 1: MAIN PIPELINE")
    logger.info("=" * 80)
    try:
        from maximize_tower_coverage import maximize_coverage
        enhanced_df = maximize_coverage(resume_from_checkpoint=True)
        results['components']['main_pipeline'] = {
            'status': 'success',
            'towers_processed': len(enhanced_df)
        }
        logger.info("✓ Main pipeline completed successfully")
    except Exception as e:
        logger.error(f"✗ Main pipeline failed: {str(e)}")
        results['components']['main_pipeline'] = {
            'status': 'failed',
            'error': str(e)
        }
        return results
    
    # Step 2: Run tests
    if run_tests:
        logger.info("\n" + "=" * 80)
        logger.info("STEP 2: AUTOMATED TESTING")
        logger.info("=" * 80)
        try:
            from automated_testing import run_tests
            test_results = run_tests()
            results['components']['testing'] = {
                'status': 'success',
                'test_results': test_results
            }
            logger.info(f"✓ Tests completed: {test_results['passed']}/{test_results['total_tests']} passed")
        except Exception as e:
            logger.warning(f"✗ Testing failed: {str(e)}")
            results['components']['testing'] = {
                'status': 'failed',
                'error': str(e)
            }
    
    # Step 3: Run benchmarks
    if run_benchmark:
        logger.info("\n" + "=" * 80)
        logger.info("STEP 3: PERFORMANCE BENCHMARKING")
        logger.info("=" * 80)
        try:
            from performance_benchmark import run_benchmark
            benchmark_results = run_benchmark()
            results['components']['benchmarking'] = {
                'status': 'success',
                'benchmark_results': benchmark_results
            }
            logger.info("✓ Benchmarking completed")
        except Exception as e:
            logger.warning(f"✗ Benchmarking failed: {str(e)}")
            results['components']['benchmarking'] = {
                'status': 'failed',
                'error': str(e)
            }
    
    # Step 4: Setup deployment
    if setup_deployment:
        logger.info("\n" + "=" * 80)
        logger.info("STEP 4: DEPLOYMENT SETUP")
        logger.info("=" * 80)
        try:
            from deployment_automation import setup_deployment
            setup_deployment()
            results['components']['deployment'] = {
                'status': 'success'
            }
            logger.info("✓ Deployment setup completed")
        except Exception as e:
            logger.warning(f"✗ Deployment setup failed: {str(e)}")
            results['components']['deployment'] = {
                'status': 'failed',
                'error': str(e)
            }
    
    # Final summary
    results['end_time'] = datetime.now().isoformat()
    results['total_components'] = len(results['components'])
    results['successful_components'] = sum(1 for c in results['components'].values() if c.get('status') == 'success')
    
    logger.info("\n" + "=" * 80)
    logger.info("COMPLETE SYSTEM RUN FINISHED")
    logger.info("=" * 80)
    logger.info(f"Components: {results['successful_components']}/{results['total_components']} successful")
    logger.info(f"Ended: {results['end_time']}")
    
    # Save results
    output_dir = PROJECT_ROOT / "data" / "outputs" / "tower_locations"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    results_file = output_dir / f"complete_system_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    import json
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    logger.info(f"\n✓ Complete system run results saved: {results_file}")
    
    return results


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Run complete tower location system')
    parser.add_argument('--no-tests', action='store_true', help='Skip automated tests')
    parser.add_argument('--no-benchmark', action='store_true', help='Skip performance benchmarks')
    parser.add_argument('--no-deployment', action='store_true', help='Skip deployment setup')
    
    args = parser.parse_args()
    
    run_complete_system(
        run_tests=not args.no_tests,
        run_benchmark=not args.no_benchmark,
        setup_deployment=not args.no_deployment
    )

