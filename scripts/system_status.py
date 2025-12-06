"""
System Status Checker
Quick status check for all system components
"""

import logging
import sys
from pathlib import Path
from typing import Dict, List

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).parent.parent


class SystemStatusChecker:
    """Check system status and dependencies"""
    
    def __init__(self):
        self.checks = []
        self.passed = 0
        self.failed = 0
    
    def check_python_version(self) -> bool:
        """Check Python version"""
        version = sys.version_info
        if version.major >= 3 and version.minor >= 8:
            self.checks.append(('Python Version', True, f"{version.major}.{version.minor}.{version.micro}"))
            self.passed += 1
            return True
        else:
            self.checks.append(('Python Version', False, f"{version.major}.{version.minor}.{version.micro} (Need 3.8+)"))
            self.failed += 1
            return False
    
    def check_dependencies(self) -> Dict[str, bool]:
        """Check required dependencies"""
        dependencies = {
            'pandas': 'pandas',
            'numpy': 'numpy',
            'requests': 'requests',
            'openpyxl': 'openpyxl',
            'folium': 'folium',
            'geopy': 'geopy',
            'rtree': 'rtree',
            'dask': 'dask',
            'flask': 'flask',
        }
        
        results = {}
        for name, module in dependencies.items():
            try:
                __import__(module)
                results[name] = True
                self.checks.append((f'Dependency: {name}', True, 'Installed'))
                self.passed += 1
            except ImportError:
                results[name] = False
                self.checks.append((f'Dependency: {name}', False, 'Not installed'))
                self.failed += 1
        
        return results
    
    def check_directories(self) -> Dict[str, bool]:
        """Check required directories"""
        dirs = {
            'Data Directory': PROJECT_ROOT / "data",
            'Output Directory': PROJECT_ROOT / "data" / "outputs" / "tower_locations",
            'Scripts Directory': PROJECT_ROOT / "scripts",
        }
        
        results = {}
        for name, path in dirs.items():
            exists = path.exists()
            results[name] = exists
            if exists:
                self.checks.append((f'Directory: {name}', True, str(path)))
                self.passed += 1
            else:
                self.checks.append((f'Directory: {name}', False, f"Missing: {path}"))
                self.failed += 1
        
        return results
    
    def check_data_files(self) -> Dict[str, bool]:
        """Check for required data files"""
        files = {
            'Nova Corrente CSV': PROJECT_ROOT / "data" / "processed" / "nova_corrente" / "nova_corrente_enriched.csv",
            'Infrastructure Planning': PROJECT_ROOT / "data" / "raw" / "infrastructure_planning" / "infrastructure_planning_regional.csv",
        }
        
        results = {}
        for name, path in files.items():
            exists = path.exists()
            results[name] = exists
            if exists:
                self.checks.append((f'Data File: {name}', True, 'Found'))
                self.passed += 1
            else:
                self.checks.append((f'Data File: {name}', False, f"Missing: {path}"))
                self.failed += 1
        
        return results
    
    def run_all_checks(self) -> Dict:
        """Run all status checks"""
        logger.info("=" * 80)
        logger.info("SYSTEM STATUS CHECK")
        logger.info("=" * 80)
        
        # Run checks
        python_ok = self.check_python_version()
        deps = self.check_dependencies()
        dirs = self.check_directories()
        files = self.check_data_files()
        
        # Summary
        total = len(self.checks)
        success_rate = (self.passed / total * 100) if total > 0 else 0
        
        summary = {
            'total_checks': total,
            'passed': self.passed,
            'failed': self.failed,
            'success_rate': round(success_rate, 2),
            'python_version_ok': python_ok,
            'dependencies': deps,
            'directories': dirs,
            'data_files': files,
            'checks': self.checks,
            'status': 'READY' if self.failed == 0 else 'ISSUES FOUND'
        }
        
        logger.info("=" * 80)
        logger.info("STATUS CHECK COMPLETE")
        logger.info("=" * 80)
        logger.info(f"Total: {total} | Passed: {self.passed} | Failed: {self.failed}")
        logger.info(f"Success Rate: {success_rate:.1f}%")
        logger.info(f"Status: {summary['status']}")
        
        return summary


def check_system_status():
    """Main status check function"""
    checker = SystemStatusChecker()
    return checker.run_all_checks()


if __name__ == '__main__':
    status = check_system_status()
    print(f"\nSystem Status: {status['status']}")
    print(f"Success Rate: {status['success_rate']}%")

