"""
Performance Profiler
Detailed performance analysis and optimization recommendations
"""

import logging
import time
import cProfile
import pstats
import io
from pathlib import Path
from typing import Dict, List, Optional, Callable
from datetime import datetime
import json
import functools

logger = logging.getLogger(__name__)


class PerformanceProfiler:
    """Performance profiler for detailed analysis"""
    
    def __init__(self):
        self.profiles = {}
        self.timings = {}
        self.memory_usage = {}
    
    def profile_function(self, func: Callable, *args, **kwargs):
        """Profile a function execution"""
        profiler = cProfile.Profile()
        profiler.enable()
        
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        
        profiler.disable()
        
        # Get profile stats
        s = io.StringIO()
        ps = pstats.Stats(profiler, stream=s)
        ps.sort_stats('cumulative')
        ps.print_stats(20)  # Top 20 functions
        
        profile_output = s.getvalue()
        
        # Store profile
        func_name = func.__name__
        self.profiles[func_name] = {
            'output': profile_output,
            'execution_time': end_time - start_time,
            'timestamp': datetime.now().isoformat()
        }
        
        logger.info(f"Profiled {func_name}: {end_time - start_time:.3f}s")
        
        return result
    
    def time_function(self, func: Callable):
        """Decorator to time function execution"""
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            result = func(*args, **kwargs)
            end_time = time.time()
            
            execution_time = end_time - start_time
            func_name = func.__name__
            
            if func_name not in self.timings:
                self.timings[func_name] = []
            
            self.timings[func_name].append({
                'execution_time': execution_time,
                'timestamp': datetime.now().isoformat(),
                'args_count': len(args),
                'kwargs_count': len(kwargs)
            })
            
            logger.debug(f"{func_name} executed in {execution_time:.3f}s")
            return result
        
        return wrapper
    
    def get_timing_stats(self, func_name: str) -> Dict:
        """Get timing statistics for a function"""
        if func_name not in self.timings:
            return {}
        
        times = [t['execution_time'] for t in self.timings[func_name]]
        
        return {
            'function': func_name,
            'call_count': len(times),
            'total_time': sum(times),
            'average_time': sum(times) / len(times),
            'min_time': min(times),
            'max_time': max(times),
            'std_dev': self._calculate_std_dev(times)
        }
    
    def _calculate_std_dev(self, values: List[float]) -> float:
        """Calculate standard deviation"""
        if len(values) < 2:
            return 0.0
        
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        return variance ** 0.5
    
    def get_all_timing_stats(self) -> Dict:
        """Get timing statistics for all functions"""
        stats = {}
        for func_name in self.timings:
            stats[func_name] = self.get_timing_stats(func_name)
        return stats
    
    def identify_bottlenecks(self, threshold_seconds: float = 1.0) -> List[Dict]:
        """Identify performance bottlenecks"""
        bottlenecks = []
        
        for func_name, stats in self.get_all_timing_stats().items():
            if stats['average_time'] > threshold_seconds:
                bottlenecks.append({
                    'function': func_name,
                    'average_time': stats['average_time'],
                    'call_count': stats['call_count'],
                    'total_time': stats['total_time'],
                    'priority': 'high' if stats['average_time'] > 5.0 else 'medium'
                })
        
        # Sort by average time
        bottlenecks.sort(key=lambda x: x['average_time'], reverse=True)
        
        return bottlenecks
    
    def generate_performance_report(self, output_file: Path):
        """Generate comprehensive performance report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'timing_stats': self.get_all_timing_stats(),
            'bottlenecks': self.identify_bottlenecks(),
            'profiles': {k: v['execution_time'] for k, v in self.profiles.items()}
        }
        
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        logger.info(f"✓ Performance report saved: {output_file}")
        return report
    
    def save_profile_report(self, func_name: str, output_file: Path):
        """Save detailed profile report for a function"""
        if func_name not in self.profiles:
            logger.warning(f"No profile found for {func_name}")
            return
        
        with open(output_file, 'w') as f:
            f.write(self.profiles[func_name]['output'])
        
        logger.info(f"✓ Profile report saved: {output_file}")


def profile_this(func: Callable):
    """Decorator to profile function"""
    profiler = PerformanceProfiler()
    
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        return profiler.profile_function(func, *args, **kwargs)
    
    return wrapper

