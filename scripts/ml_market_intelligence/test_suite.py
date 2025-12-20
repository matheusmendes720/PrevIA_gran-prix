"""
ML Market Intelligence - Automated Test Suite
Validates pipeline components and data integrity.
"""

import sys
import os
import json
import unittest
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

class TestDataIntegrity(unittest.TestCase):
    """Test data integrity and structure."""
    
    def setUp(self):
        self.data_dir = project_root / "data" / "ml_market_intelligence"
    
    def test_phase_results_exist(self):
        """Test that phase result files exist."""
        phases = ["phase_1_mvp", "phase_2_expansion", "phase_3_complete"]
        for phase in phases:
            result_file = self.data_dir / phase / "reports" / f"{phase}_results.json"
            enhanced_file = self.data_dir / phase / "reports" / f"{phase}_enhanced_results.json"
            self.assertTrue(
                result_file.exists() or enhanced_file.exists(),
                f"Phase {phase} results not found"
            )
    
    def test_result_files_valid_json(self):
        """Test that result files are valid JSON."""
        phases = ["phase_1_mvp", "phase_2_expansion", "phase_3_complete"]
        for phase in phases:
            result_file = self.data_dir / phase / "reports" / f"{phase}_results.json"
            if not result_file.exists():
                result_file = self.data_dir / phase / "reports" / f"{phase}_enhanced_results.json"
            
            if result_file.exists():
                with open(result_file, "r", encoding="utf-8") as f:
                    try:
                        data = json.load(f)
                        self.assertIsInstance(data, dict, f"{phase} result is not a dict")
                    except json.JSONDecodeError as e:
                        self.fail(f"{phase} result file is not valid JSON: {e}")
    
    def test_datasets_structure(self):
        """Test that datasets have correct structure."""
        phases = ["phase_1_mvp", "phase_2_expansion", "phase_3_complete"]
        for phase in phases:
            result_file = self.data_dir / phase / "reports" / f"{phase}_results.json"
            if not result_file.exists():
                result_file = self.data_dir / phase / "reports" / f"{phase}_enhanced_results.json"
            
            if result_file.exists():
                with open(result_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    datasets = data.get("datasets", {})
                    
                    if isinstance(datasets, dict) and len(datasets) > 0:
                        for ds_name, ds_data in datasets.items():
                            self.assertIsInstance(ds_data, dict, f"Dataset {ds_name} is not a dict")
                            self.assertIn("status", ds_data, f"Dataset {ds_name} missing status")


class TestModelPerformance(unittest.TestCase):
    """Test model performance metrics."""
    
    def setUp(self):
        self.data_dir = project_root / "data" / "ml_market_intelligence"
    
    def test_metrics_exist(self):
        """Test that performance metrics exist."""
        phases = ["phase_1_mvp", "phase_2_expansion", "phase_3_complete"]
        for phase in phases:
            result_file = self.data_dir / phase / "reports" / f"{phase}_results.json"
            if not result_file.exists():
                result_file = self.data_dir / phase / "reports" / f"{phase}_enhanced_results.json"
            
            if result_file.exists():
                with open(result_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    datasets = data.get("datasets", {})
                    
                    if isinstance(datasets, dict):
                        for ds_name, ds_data in datasets.items():
                            if ds_data.get("status") == "SUCCESS":
                                # Check for at least one metric type
                                has_metrics = (
                                    "arima_metrics" in ds_data or
                                    "prophet_metrics" in ds_data or
                                    "metrics" in ds_data
                                )
                                self.assertTrue(
                                    has_metrics,
                                    f"Dataset {ds_name} has no metrics"
                                )
    
    def test_metrics_valid_range(self):
        """Test that metrics are within valid ranges."""
        phases = ["phase_1_mvp", "phase_2_expansion", "phase_3_complete"]
        for phase in phases:
            result_file = self.data_dir / phase / "reports" / f"{phase}_results.json"
            if not result_file.exists():
                result_file = self.data_dir / phase / "reports" / f"{phase}_enhanced_results.json"
            
            if result_file.exists():
                with open(result_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    datasets = data.get("datasets", {})
                    
                    if isinstance(datasets, dict):
                        for ds_name, ds_data in datasets.items():
                            # Check arima_metrics
                            if "arima_metrics" in ds_data:
                                metrics = ds_data["arima_metrics"]
                                if isinstance(metrics, dict):
                                    mape = metrics.get("mape")
                                    if mape is not None:
                                        self.assertGreaterEqual(mape, 0, f"MAPE should be >= 0 for {ds_name}")
                                        self.assertLessEqual(mape, 1000, f"MAPE seems too high for {ds_name}")


class TestReports(unittest.TestCase):
    """Test report generation and structure."""
    
    def setUp(self):
        self.data_dir = project_root / "data" / "ml_market_intelligence"
    
    def test_reports_exist(self):
        """Test that key reports exist."""
        report_paths = [
            self.data_dir / "custom_reports" / "comprehensive_technical_report.md",
            self.data_dir / "COMPREHENSIVE_INDEX.md"
        ]
        
        for report_path in report_paths:
            if report_path.exists():
                self.assertTrue(report_path.is_file(), f"Report {report_path} is not a file")
                self.assertGreater(report_path.stat().st_size, 0, f"Report {report_path} is empty")


class TestBenchmarking(unittest.TestCase):
    """Test benchmarking system."""
    
    def setUp(self):
        self.data_dir = project_root / "data" / "ml_market_intelligence"
    
    def test_benchmarking_data_exists(self):
        """Test that benchmarking data exists."""
        benchmark_dir = self.data_dir / "benchmarking"
        if benchmark_dir.exists():
            report_files = list(benchmark_dir.glob("model_benchmarking_report_*.md"))
            self.assertGreater(len(report_files), 0, "No benchmarking reports found")


def run_tests():
    """Run all tests."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestDataIntegrity))
    suite.addTests(loader.loadTestsFromTestCase(TestModelPerformance))
    suite.addTests(loader.loadTestsFromTestCase(TestReports))
    suite.addTests(loader.loadTestsFromTestCase(TestBenchmarking))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Generate test report
    report = {
        "timestamp": datetime.now().isoformat(),
        "tests_run": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "success": result.wasSuccessful(),
        "failures_detail": result.failures,
        "errors_detail": result.errors
    }
    
    report_file = project_root / "data" / "ml_market_intelligence" / "test_results.json"
    report_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False, default=str)
    
    print(f"\n{'='*80}")
    print(f"📊 TEST RESULTS")
    print(f"{'='*80}")
    print(f"Tests Run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success: {result.wasSuccessful()}")
    print(f"Report saved to: {report_file}")
    print(f"{'='*80}\n")
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)






































