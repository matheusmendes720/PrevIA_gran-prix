"""
Workflow Automation
Automates common workflows and data pipelines
"""

import logging
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional, Callable
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)


class WorkflowAutomation:
    """Automate common workflows"""
    
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.workflows = {}
    
    def register_workflow(self, name: str, workflow_func: Callable, schedule: Optional[str] = None):
        """Register a workflow"""
        self.workflows[name] = {
            'function': workflow_func,
            'schedule': schedule,
            'last_run': None,
            'run_count': 0
        }
        logger.info(f"Registered workflow: {name}")
    
    def run_workflow(self, name: str, *args, **kwargs):
        """Run a specific workflow"""
        if name not in self.workflows:
            raise ValueError(f"Workflow '{name}' not found")
        
        workflow = self.workflows[name]
        logger.info(f"Running workflow: {name}")
        
        try:
            result = workflow['function'](*args, **kwargs)
            workflow['last_run'] = datetime.now().isoformat()
            workflow['run_count'] += 1
            logger.info(f"✓ Workflow '{name}' completed successfully")
            return result
        except Exception as e:
            logger.error(f"✗ Workflow '{name}' failed: {str(e)}")
            raise
    
    def run_scheduled_workflows(self):
        """Run all scheduled workflows"""
        logger.info("Checking scheduled workflows...")
        
        for name, workflow in self.workflows.items():
            if workflow['schedule']:
                # Check if workflow should run
                if self._should_run(workflow):
                    logger.info(f"Running scheduled workflow: {name}")
                    try:
                        self.run_workflow(name)
                    except Exception as e:
                        logger.error(f"Scheduled workflow '{name}' failed: {str(e)}")
    
    def _should_run(self, workflow: Dict) -> bool:
        """Check if workflow should run based on schedule"""
        if not workflow['schedule']:
            return False
        
        if not workflow['last_run']:
            return True
        
        last_run = datetime.fromisoformat(workflow['last_run'])
        now = datetime.now()
        
        schedule = workflow['schedule']
        if schedule == 'daily':
            return (now - last_run).days >= 1
        elif schedule == 'weekly':
            return (now - last_run).days >= 7
        elif schedule == 'monthly':
            return (now - last_run).days >= 30
        
        return False


class DataPipeline:
    """Automated data pipeline"""
    
    def __init__(self, steps: List[Callable]):
        self.steps = steps
        self.results = []
    
    def execute(self, initial_data=None):
        """Execute pipeline steps"""
        logger.info(f"Executing pipeline with {len(self.steps)} steps...")
        
        data = initial_data
        
        for i, step in enumerate(self.steps, 1):
            logger.info(f"Step {i}/{len(self.steps)}: {step.__name__}")
            try:
                data = step(data)
                self.results.append({
                    'step': step.__name__,
                    'success': True,
                    'data_shape': data.shape if hasattr(data, 'shape') else None
                })
            except Exception as e:
                logger.error(f"Step {i} failed: {str(e)}")
                self.results.append({
                    'step': step.__name__,
                    'success': False,
                    'error': str(e)
                })
                raise
        
        logger.info("✓ Pipeline execution complete")
        return data


def create_standard_pipeline():
    """Create standard tower location pipeline"""
    from extract_tower_locations import TowerLocationExtractor
    from advanced_features import apply_advanced_features
    from generate_tower_location_report import TowerLocationReportGenerator
    
    def step1_extract(data):
        extractor = TowerLocationExtractor()
        return extractor.consolidate_all_locations()
    
    def step2_enhance(data):
        enhanced, _ = apply_advanced_features(data)
        return enhanced
    
    def step3_report(data):
        generator = TowerLocationReportGenerator(data)
        generator.generate_all_reports()
        return data
    
    return DataPipeline([step1_extract, step2_enhance, step3_report])

