"""
Deployment Automation Scripts
Automates deployment, scheduling, and maintenance tasks
"""

import logging
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Optional
import subprocess
import sys

logger = logging.getLogger(__name__)


class DeploymentAutomation:
    """Automate deployment and scheduling"""
    
    def __init__(self, project_root: Path):
        self.project_root = Path(project_root)
        self.scripts_dir = self.project_root / "scripts"
        self.config_file = self.project_root / "deployment_config.json"
    
    def create_scheduled_task_windows(self, schedule: str = "daily") -> str:
        """Create Windows scheduled task"""
        script_path = self.scripts_dir / "maximize_tower_coverage.py"
        python_exe = sys.executable
        
        # Schedule options
        schedules = {
            "daily": "/SC DAILY /ST 02:00",
            "weekly": "/SC WEEKLY /D MON /ST 02:00",
            "monthly": "/SC MONTHLY /D 1 /ST 02:00",
        }
        
        schedule_cmd = schedules.get(schedule, schedules["daily"])
        
        task_name = "NovaCorrente_TowerLocation_Update"
        command = f'schtasks /CREATE /TN "{task_name}" /TR "{python_exe} {script_path}" {schedule_cmd} /F'
        
        return command
    
    def create_cron_job_linux(self, schedule: str = "daily") -> str:
        """Create Linux cron job"""
        script_path = self.scripts_dir / "maximize_tower_coverage.py"
        python_exe = sys.executable
        
        # Cron schedule
        schedules = {
            "daily": "0 2 * * *",  # 2 AM daily
            "weekly": "0 2 * * 1",  # 2 AM Monday
            "monthly": "0 2 1 * *",  # 2 AM 1st of month
        }
        
        cron_schedule = schedules.get(schedule, schedules["daily"])
        cron_line = f"{cron_schedule} {python_exe} {script_path} >> /var/log/tower_location.log 2>&1"
        
        return cron_line
    
    def generate_deployment_config(self) -> Dict:
        """Generate deployment configuration"""
        config = {
            'deployment_date': datetime.now().isoformat(),
            'schedule': {
                'enabled': True,
                'frequency': 'daily',
                'time': '02:00',
            },
            'notifications': {
                'enabled': False,
                'email': None,
                'webhook': None,
            },
            'retention': {
                'keep_reports_days': 30,
                'keep_logs_days': 90,
                'keep_checkpoints_days': 7,
            },
            'performance': {
                'timeout_multiplier': 1.0,
                'batch_size': 1000,
                'enable_optimization': True,
            },
            'data_sources': {
                'anatel_enabled': True,
                'opencellid_enabled': True,
                'web_scraping_enabled': False,
                'research_integration_enabled': True,
            }
        }
        
        return config
    
    def save_deployment_config(self, config: Dict):
        """Save deployment configuration"""
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=2, default=str)
        logger.info(f"✓ Deployment config saved: {self.config_file}")
    
    def create_deployment_script(self, platform: str = "windows") -> Path:
        """Create deployment script"""
        if platform == "windows":
            script_content = f"""@echo off
REM Nova Corrente Tower Location System - Deployment Script
REM Generated: {datetime.now().isoformat()}

echo Starting Tower Location System Deployment...

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found!
    pause
    exit /b 1
)

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Run system
echo Running tower location system...
python scripts\\maximize_tower_coverage.py

echo.
echo Deployment complete!
pause
"""
            script_path = self.project_root / "deploy.bat"
        else:
            script_content = f"""#!/bin/bash
# Nova Corrente Tower Location System - Deployment Script
# Generated: {datetime.now().isoformat()}

echo "Starting Tower Location System Deployment..."

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 not found!"
    exit 1
fi

# Install dependencies
echo "Installing dependencies..."
pip3 install -r requirements.txt

# Run system
echo "Running tower location system..."
python3 scripts/maximize_tower_coverage.py

echo ""
echo "Deployment complete!"
"""
            script_path = self.project_root / "deploy.sh"
        
        with open(script_path, 'w') as f:
            f.write(script_content)
        
        if platform != "windows":
            import os
            os.chmod(script_path, 0o755)
        
        logger.info(f"✓ Deployment script created: {script_path}")
        return script_path


def setup_deployment():
    """Setup deployment automation"""
    project_root = Path(__file__).parent.parent
    automation = DeploymentAutomation(project_root)
    
    # Generate config
    config = automation.generate_deployment_config()
    automation.save_deployment_config(config)
    
    # Create deployment scripts
    automation.create_deployment_script("windows")
    automation.create_deployment_script("linux")
    
    # Generate scheduling commands
    logger.info("\nWindows Scheduled Task Command:")
    logger.info(automation.create_scheduled_task_windows("daily"))
    
    logger.info("\nLinux Cron Job:")
    logger.info(automation.create_cron_job_linux("daily"))
    
    logger.info("\n✓ Deployment automation setup complete!")


if __name__ == '__main__':
    setup_deployment()

