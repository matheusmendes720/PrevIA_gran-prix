"""
Phase 0: Setup and Validation
Validates environment, existing classes, and data availability
"""
import sys
from pathlib import Path
from typing import Dict, List, Tuple, Any
import importlib
import inspect

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from backend.config.logging_config import get_logger

logger = get_logger('ml_market_intelligence.phase_0_setup')


class Phase0Setup:
    """
    Phase 0: Setup and validation
    """
    
    def __init__(self):
        """Initialize Phase 0 setup"""
        self.project_root = project_root
        self.validation_results = {}
        
    def validate_environment(self) -> Dict[str, Any]:
        """
        Validate Python environment and dependencies
        
        Returns:
            Dictionary with validation results
        """
        logger.info("Validating Python environment...")
        results = {
            'python_version': sys.version,
            'dependencies': {},
            'status': 'PENDING'
        }
        
        required_packages = [
            'pandas', 'numpy', 'scikit-learn', 'prophet', 
            'statsmodels', 'tensorflow', 'fastapi', 'sqlalchemy'
        ]
        
        missing_packages = []
        for package in required_packages:
            try:
                mod = importlib.import_module(package)
                version = getattr(mod, '__version__', 'unknown')
                results['dependencies'][package] = {
                    'installed': True,
                    'version': version
                }
            except ImportError:
                results['dependencies'][package] = {
                    'installed': False,
                    'version': None
                }
                missing_packages.append(package)
        
        if missing_packages:
            results['status'] = 'FAILED'
            results['missing_packages'] = missing_packages
            logger.error(f"Missing packages: {missing_packages}")
        else:
            results['status'] = 'SUCCESS'
            logger.info("All required packages installed")
        
        return results
    
    def validate_existing_classes(self) -> Dict[str, Any]:
        """
        Validate that all required classes exist and are importable
        
        Returns:
            Dictionary with class validation results
        """
        logger.info("Validating existing classes...")
        results = {
            'classes': {},
            'status': 'PENDING'
        }
        
        # Initialize missing_classes list
        missing_classes = []
        
        # Check for specific classes with circular imports
        # Initialize ml_models if not exists
        if 'ml_models' not in results['classes']:
            results['classes']['ml_models'] = {}
        
        try:
            from backend.services.ml_models.prophet_model import ProphetModel
            results['classes']['ml_models']['backend.services.ml_models.prophet_model.ProphetModel'] = {
                'exists': True,
                'is_class': True,
                'methods': [m for m in dir(ProphetModel) if not m.startswith('_')]
            }
        except ImportError as e:
            results['classes']['ml_models']['backend.services.ml_models.prophet_model.ProphetModel'] = {
                'exists': False,
                'error': str(e)
            }
            missing_classes.append('backend.services.ml_models.prophet_model.ProphetModel')
            logger.warning(f"! ProphetModel not available: {e}")
        
        if missing_classes:
            results['status'] = 'PARTIAL'
            results['missing_classes'] = missing_classes
            logger.warning(f"Some classes missing: {len(missing_classes)}")
        else:
            results['status'] = 'SUCCESS'
            logger.info("All required classes validated")
        
        return results
    
    def validate_data_availability(self) -> Dict[str, Any]:
        """
        Validate availability of datasets
        
        Returns:
            Dictionary with data availability results
        """
        logger.info("Validating data availability...")
        results = {
            'datasets': {},
            'status': 'PENDING'
        }
        
        # MVP datasets
        mvp_datasets = {
            'zenodo_broadband_brazil': 'data/processed/zenodo_broadband_brazil_preprocessed.csv',
            'brazilian_operators_structured': 'data/raw/brazilian_operators_structured/brazilian_operators_market_structured.csv',
            'brazilian_demand_factors': 'data/raw/brazilian_demand_factors/brazilian_demand_factors_structured.csv',
            'kaggle_equipment_failure': 'data/processed/kaggle_equipment_failure_preprocessed.csv',
            'github_network_fault': 'data/raw/github_network_fault/',
        }
        
        available_datasets = []
        missing_datasets = []
        
        for dataset_name, path in mvp_datasets.items():
            full_path = self.project_root / path
            exists = full_path.exists()
            results['datasets'][dataset_name] = {
                'path': str(full_path),
                'exists': exists,
                'size': full_path.stat().st_size if exists else 0
            }
            
            if exists:
                available_datasets.append(dataset_name)
                logger.info(f"[OK] {dataset_name} available at {path}")
            else:
                missing_datasets.append(dataset_name)
                logger.warning(f"[FAIL] {dataset_name} not found at {path}")
        
        results['available_count'] = len(available_datasets)
        results['missing_count'] = len(missing_datasets)
        results['available_datasets'] = available_datasets
        results['missing_datasets'] = missing_datasets
        
        if missing_datasets:
            results['status'] = 'PARTIAL'
        else:
            results['status'] = 'SUCCESS'
        
        return results
    
    def create_output_directories(self) -> Dict[str, Any]:
        """
        Create output directory structure
        
        Returns:
            Dictionary with directory creation results
        """
        logger.info("Creating output directory structure...")
        results = {
            'directories': {},
            'status': 'PENDING'
        }
        
        base_dir = self.project_root / 'data' / 'ml_market_intelligence'
        
        directories = [
            'phase_1_mvp/processed_data',
            'phase_1_mvp/models',
            'phase_1_mvp/forecasts',
            'phase_1_mvp/reports',
            'phase_2_expansion/processed_data',
            'phase_2_expansion/models',
            'phase_2_expansion/forecasts',
            'phase_2_expansion/market_intelligence',
            'phase_2_expansion/reports',
            'phase_3_complete/processed_data',
            'phase_3_complete/models',
            'phase_3_complete/forecasts',
            'phase_3_complete/market_intelligence',
            'phase_3_complete/reports',
            'phase_4_reports/executive_reports',
            'phase_4_reports/technical_reports',
            'phase_4_reports/dashboards',
            'phase_5_optimization/performance_reports',
            'phase_5_optimization/deployment_artifacts',
        ]
        
        created = []
        failed = []
        
        for dir_path in directories:
            full_path = base_dir / dir_path
            try:
                full_path.mkdir(parents=True, exist_ok=True)
                results['directories'][dir_path] = {
                    'path': str(full_path),
                    'created': True
                }
                created.append(dir_path)
                logger.debug(f"[OK] Created {dir_path}")
            except Exception as e:
                results['directories'][dir_path] = {
                    'path': str(full_path),
                    'created': False,
                    'error': str(e)
                }
                failed.append(dir_path)
                logger.error(f"[FAIL] Failed to create {dir_path}: {e}")
        
        results['created_count'] = len(created)
        results['failed_count'] = len(failed)
        results['created'] = created
        results['failed'] = failed
        
        if failed:
            results['status'] = 'PARTIAL'
        else:
            results['status'] = 'SUCCESS'
        
        logger.info(f"Created {len(created)} directories, {len(failed)} failed")
        return results
    
    def run_validation(self) -> Dict[str, Any]:
        """
        Run complete Phase 0 validation
        
        Returns:
            Complete validation results
        """
        logger.info("=" * 80)
        logger.info("PHASE 0: SETUP AND VALIDATION")
        logger.info("=" * 80)
        
        validation_results = {
            'environment': self.validate_environment(),
            'classes': self.validate_existing_classes(),
            'data': self.validate_data_availability(),
            'directories': self.create_output_directories(),
            'overall_status': 'PENDING'
        }
        
        # Determine overall status
        statuses = [
            validation_results['environment']['status'],
            validation_results['classes']['status'],
            validation_results['data']['status'],
            validation_results['directories']['status']
        ]
        
        if all(s == 'SUCCESS' for s in statuses):
            validation_results['overall_status'] = 'SUCCESS'
        elif any(s == 'FAILED' for s in statuses):
            validation_results['overall_status'] = 'FAILED'
        else:
            validation_results['overall_status'] = 'PARTIAL'
        
        logger.info("=" * 80)
        logger.info(f"PHASE 0 VALIDATION COMPLETE: {validation_results['overall_status']}")
        logger.info("=" * 80)
        
        return validation_results


def main():
    """Main execution function"""
    setup = Phase0Setup()
    results = setup.run_validation()
    
    # Save results
    import json
    output_file = project_root / 'data' / 'ml_market_intelligence' / 'phase_0_validation_results.json'
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    logger.info(f"Validation results saved to {output_file}")
    
    return results


if __name__ == '__main__':
    main()

