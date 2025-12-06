"""
Automated Testing Suite for Tower Location System
Comprehensive tests for all components
"""

import logging
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple
import json
from datetime import datetime

logger = logging.getLogger(__name__)


class TowerSystemTester:
    """Comprehensive test suite for tower location system"""
    
    def __init__(self):
        self.test_results = []
        self.passed = 0
        self.failed = 0
    
    def test_data_extraction(self) -> Tuple[bool, str]:
        """Test tower location extraction"""
        try:
            from extract_tower_locations import TowerLocationExtractor
            
            extractor = TowerLocationExtractor()
            df = extractor.consolidate_all_locations()
            
            # Validate
            assert not df.empty, "Extraction returned empty DataFrame"
            assert len(df) >= 18000, f"Expected 18000+ towers, got {len(df)}"
            assert 'tower_id' in df.columns, "Missing tower_id column"
            assert 'latitude' in df.columns, "Missing latitude column"
            assert 'longitude' in df.columns, "Missing longitude column"
            
            return True, f"✓ Extraction test passed: {len(df)} towers extracted"
        except Exception as e:
            return False, f"✗ Extraction test failed: {str(e)}"
    
    def test_coordinate_generation(self) -> Tuple[bool, str]:
        """Test coordinate generation"""
        try:
            from extract_tower_locations import TowerLocationExtractor
            
            extractor = TowerLocationExtractor()
            zones_df = extractor.extract_maintenance_zones()
            towers_df = extractor.generate_tower_coordinates(zones_df)
            
            # Validate coordinates
            assert not towers_df.empty, "No towers generated"
            assert all(towers_df['latitude'].between(-33.75, 5.27)), "Latitude out of bounds"
            assert all(towers_df['longitude'].between(-73.99, -28.84)), "Longitude out of bounds"
            
            return True, f"✓ Coordinate generation test passed: {len(towers_df)} towers"
        except Exception as e:
            return False, f"✗ Coordinate generation test failed: {str(e)}"
    
    def test_spatial_index(self) -> Tuple[bool, str]:
        """Test spatial index functionality"""
        try:
            import sys
            sys.path.append(str(Path(__file__).parent.parent / "nova-corrente-workspace" / 
                               "feature-engineering" / "bifurcation-a-data-integration" / "features" / "towers"))
            from spatial_index import SpatialIndex
            
            # Create test data
            test_towers = pd.DataFrame({
                'tower_id': ['T001', 'T002', 'T003'],
                'latitude': [-23.5505, -22.9068, -19.9167],
                'longitude': [-46.6333, -43.1729, -43.9345],
            })
            
            index = SpatialIndex(test_towers)
            nearest = index.find_nearest_tower(-23.5, -46.5)
            
            assert nearest is not None, "Nearest tower not found"
            assert 'tower_id' in nearest, "Missing tower_id in result"
            
            return True, "✓ Spatial index test passed"
        except Exception as e:
            return False, f"✗ Spatial index test failed: {str(e)}"
    
    def test_data_validation(self) -> Tuple[bool, str]:
        """Test data validation"""
        try:
            import sys
            sys.path.append(str(Path(__file__).parent.parent / "nova-corrente-workspace" / 
                               "feature-engineering" / "bifurcation-a-data-integration" / "features" / "towers"))
            from data_validator import DataValidator
            
            # Create test data
            test_towers = pd.DataFrame({
                'tower_id': ['T001', 'T002', 'T003'],
                'latitude': [-23.5505, -22.9068, -19.9167],
                'longitude': [-46.6333, -43.1729, -43.9345],
            })
            
            validator = DataValidator()
            results = validator.validate_all(test_towers, expected_count=3)
            
            assert 'summary' in results, "Missing summary in validation results"
            assert results['summary']['overall_status'] in ['VALID', 'NEEDS_REVIEW'], "Invalid status"
            
            return True, "✓ Data validation test passed"
        except Exception as e:
            return False, f"✗ Data validation test failed: {str(e)}"
    
    def test_report_generation(self) -> Tuple[bool, str]:
        """Test report generation"""
        try:
            from generate_tower_location_report import TowerLocationReportGenerator
            
            # Create test data
            test_towers = pd.DataFrame({
                'tower_id': ['T001', 'T002'],
                'latitude': [-23.5505, -22.9068],
                'longitude': [-46.6333, -43.1729],
                'region': ['Southeast', 'Southeast'],
                'state_code': ['SP', 'RJ'],
            })
            
            generator = TowerLocationReportGenerator(test_towers)
            reports = generator.generate_all_reports()
            
            assert 'csv' in reports, "CSV report not generated"
            assert Path(reports['csv']).exists(), "CSV file not found"
            
            return True, f"✓ Report generation test passed: {len(reports)} formats"
        except Exception as e:
            return False, f"✗ Report generation test failed: {str(e)}"
    
    def test_advanced_features(self) -> Tuple[bool, str]:
        """Test advanced features"""
        try:
            from advanced_features import apply_advanced_features
            
            # Create test data
            test_towers = pd.DataFrame({
                'tower_id': ['T001', 'T002', 'T003'],
                'latitude': [-23.5505, -22.9068, -19.9167],
                'longitude': [-46.6333, -43.1729, -43.9345],
                'status': ['active', 'maintenance', 'inactive'],
                'priority': ['High', 'Medium', 'Low'],
            })
            
            enhanced_df, report = apply_advanced_features(test_towers)
            
            assert not enhanced_df.empty, "Enhanced DataFrame is empty"
            assert 'quality' in report, "Missing quality report"
            assert 'insights' in report, "Missing insights report"
            
            return True, "✓ Advanced features test passed"
        except Exception as e:
            return False, f"✗ Advanced features test failed: {str(e)}"
    
    def run_all_tests(self) -> Dict:
        """Run all tests"""
        logger.info("=" * 80)
        logger.info("RUNNING AUTOMATED TEST SUITE")
        logger.info("=" * 80)
        
        tests = [
            ("Data Extraction", self.test_data_extraction),
            ("Coordinate Generation", self.test_coordinate_generation),
            ("Spatial Index", self.test_spatial_index),
            ("Data Validation", self.test_data_validation),
            ("Report Generation", self.test_report_generation),
            ("Advanced Features", self.test_advanced_features),
        ]
        
        for test_name, test_func in tests:
            logger.info(f"\nRunning: {test_name}...")
            success, message = test_func()
            
            self.test_results.append({
                'test': test_name,
                'success': success,
                'message': message,
                'timestamp': datetime.now().isoformat()
            })
            
            if success:
                self.passed += 1
                logger.info(message)
            else:
                self.failed += 1
                logger.error(message)
        
        # Summary
        total = len(tests)
        success_rate = (self.passed / total * 100) if total > 0 else 0
        
        summary = {
            'total_tests': total,
            'passed': self.passed,
            'failed': self.failed,
            'success_rate': round(success_rate, 2),
            'results': self.test_results,
            'timestamp': datetime.now().isoformat()
        }
        
        logger.info("=" * 80)
        logger.info("TEST SUITE COMPLETE")
        logger.info("=" * 80)
        logger.info(f"Total: {total} | Passed: {self.passed} | Failed: {self.failed}")
        logger.info(f"Success Rate: {success_rate:.1f}%")
        
        return summary


def run_tests():
    """Main test execution"""
    tester = TowerSystemTester()
    results = tester.run_all_tests()
    
    # Save results
    output_dir = Path(__file__).parent.parent / "data" / "outputs" / "tower_locations"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    results_file = output_dir / f"test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    logger.info(f"\n✓ Test results saved: {results_file}")
    
    return results


if __name__ == '__main__':
    run_tests()

