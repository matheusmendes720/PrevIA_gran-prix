"""
Performance Benchmarking for Tower Location System
Measures execution time and resource usage
"""

import time
import logging
import psutil
import os
from pathlib import Path
from typing import Dict, List
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class PerformanceBenchmark:
    """Benchmark system performance"""
    
    def __init__(self):
        self.benchmarks = []
        self.process = psutil.Process(os.getpid())
    
    def measure_execution(self, func, *args, **kwargs) -> Dict:
        """Measure execution time and memory for a function"""
        # Memory before
        mem_before = self.process.memory_info().rss / 1024 / 1024  # MB
        
        # Time execution
        start_time = time.time()
        result = func(*args, **kwargs)
        execution_time = time.time() - start_time
        
        # Memory after
        mem_after = self.process.memory_info().rss / 1024 / 1024  # MB
        mem_used = mem_after - mem_before
        
        benchmark = {
            'function': func.__name__,
            'execution_time_seconds': round(execution_time, 3),
            'memory_before_mb': round(mem_before, 2),
            'memory_after_mb': round(mem_after, 2),
            'memory_used_mb': round(mem_used, 2),
            'timestamp': datetime.now().isoformat()
        }
        
        self.benchmarks.append(benchmark)
        return benchmark, result
    
    def benchmark_extraction(self) -> Dict:
        """Benchmark extraction process"""
        from extract_tower_locations import TowerLocationExtractor
        
        extractor = TowerLocationExtractor()
        benchmark, result = self.measure_execution(extractor.consolidate_all_locations)
        
        benchmark['towers_extracted'] = len(result) if hasattr(result, '__len__') else 0
        benchmark['towers_per_second'] = round(benchmark['towers_extracted'] / benchmark['execution_time_seconds'], 2) if benchmark['execution_time_seconds'] > 0 else 0
        
        return benchmark
    
    def benchmark_processing(self, towers_df) -> Dict:
        """Benchmark data processing"""
        from advanced_features import apply_advanced_features
        
        benchmark, result = self.measure_execution(apply_advanced_features, towers_df)
        return benchmark
    
    def benchmark_spatial_queries(self, towers_df) -> Dict:
        """Benchmark spatial queries"""
        import sys
        sys.path.append(str(Path(__file__).parent.parent / "nova-corrente-workspace" / 
                           "feature-engineering" / "bifurcation-a-data-integration" / "features" / "towers"))
        from spatial_index import SpatialIndex
        
        # Build index
        index_start = time.time()
        index = SpatialIndex(towers_df.head(1000))  # Sample for speed
        index_time = time.time() - index_start
        
        # Query
        query_start = time.time()
        for _ in range(100):
            index.find_nearest_tower(-23.5, -46.5)
        query_time = time.time() - query_start
        
        return {
            'index_build_time_seconds': round(index_time, 3),
            'query_time_seconds': round(query_time, 3),
            'queries_per_second': round(100 / query_time, 2) if query_time > 0 else 0,
            'timestamp': datetime.now().isoformat()
        }
    
    def run_full_benchmark(self) -> Dict:
        """Run complete benchmark suite"""
        logger.info("=" * 80)
        logger.info("RUNNING PERFORMANCE BENCHMARK")
        logger.info("=" * 80)
        
        results = {
            'benchmark_date': datetime.now().isoformat(),
            'system_info': {
                'cpu_count': psutil.cpu_count(),
                'total_memory_gb': round(psutil.virtual_memory().total / 1024 / 1024 / 1024, 2),
                'available_memory_gb': round(psutil.virtual_memory().available / 1024 / 1024 / 1024, 2),
            },
            'benchmarks': {}
        }
        
        # Benchmark extraction
        logger.info("\n[1/3] Benchmarking extraction...")
        try:
            extraction_bench = self.benchmark_extraction()
            results['benchmarks']['extraction'] = extraction_bench
            logger.info(f"✓ Extraction: {extraction_bench['execution_time_seconds']}s, {extraction_bench.get('towers_per_second', 0)} towers/sec")
        except Exception as e:
            logger.error(f"✗ Extraction benchmark failed: {str(e)}")
        
        # Benchmark processing (if extraction succeeded)
        if 'extraction' in results['benchmarks']:
            logger.info("\n[2/3] Benchmarking processing...")
            try:
                from extract_tower_locations import TowerLocationExtractor
                extractor = TowerLocationExtractor()
                towers_df = extractor.consolidate_all_locations().head(1000)  # Sample
                
                processing_bench = self.benchmark_processing(towers_df)
                results['benchmarks']['processing'] = processing_bench
                logger.info(f"✓ Processing: {processing_bench['execution_time_seconds']}s")
            except Exception as e:
                logger.error(f"✗ Processing benchmark failed: {str(e)}")
        
        # Benchmark spatial queries
        logger.info("\n[3/3] Benchmarking spatial queries...")
        try:
            from extract_tower_locations import TowerLocationExtractor
            extractor = TowerLocationExtractor()
            towers_df = extractor.consolidate_all_locations().head(1000)  # Sample
            
            spatial_bench = self.benchmark_spatial_queries(towers_df)
            results['benchmarks']['spatial_queries'] = spatial_bench
            logger.info(f"✓ Spatial queries: {spatial_bench['queries_per_second']} queries/sec")
        except Exception as e:
            logger.error(f"✗ Spatial queries benchmark failed: {str(e)}")
        
        logger.info("=" * 80)
        logger.info("BENCHMARK COMPLETE")
        logger.info("=" * 80)
        
        return results


def run_benchmark():
    """Main benchmark execution"""
    benchmark = PerformanceBenchmark()
    results = benchmark.run_full_benchmark()
    
    # Save results
    output_dir = Path(__file__).parent.parent / "data" / "outputs" / "tower_locations"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    results_file = output_dir / f"benchmark_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    logger.info(f"\n✓ Benchmark results saved: {results_file}")
    
    return results


if __name__ == '__main__':
    run_benchmark()

