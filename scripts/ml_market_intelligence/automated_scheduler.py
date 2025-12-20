"""
ML Market Intelligence - Automated Scheduler
Schedules and automates pipeline execution with configurable intervals.
"""

import sys
import os
import json
import schedule
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, Any
import subprocess

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

class AutomatedScheduler:
    """Automated scheduler for ML Market Intelligence pipeline."""
    
    def __init__(self, config_path: str = None):
        self.base_dir = Path(__file__).parent
        self.data_dir = project_root / "data" / "ml_market_intelligence"
        self.config_dir = self.data_dir / "scheduler"
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        self.config_path = config_path or (self.config_dir / "scheduler_config.json")
        self.config = self.load_config()
        self.log_file = self.config_dir / "scheduler_log.json"
        self.logs = self.load_logs()
    
    def load_config(self) -> Dict[str, Any]:
        """Load scheduler configuration."""
        default_config = {
            "enabled": True,
            "schedule_type": "daily",  # daily, weekly, hourly, custom
            "schedule_time": "02:00",  # HH:MM format
            "schedule_day": "monday",  # For weekly schedule
            "scripts_to_run": [
                "execute_all_pipeline.py"
            ],
            "notifications": {
                "enabled": False,
                "email": None,
                "webhook": None
            },
            "retry_on_failure": True,
            "max_retries": 3,
            "backup_before_run": True
        }
        
        if self.config_path.exists():
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    user_config = json.load(f)
                    default_config.update(user_config)
            except Exception as e:
                print(f"⚠️  Error loading config: {e}. Using defaults.")
        
        return default_config
    
    def save_config(self):
        """Save scheduler configuration."""
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
    
    def load_logs(self) -> list:
        """Load execution logs."""
        if self.log_file.exists():
            try:
                with open(self.log_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []
    
    def save_logs(self):
        """Save execution logs."""
        with open(self.log_file, "w", encoding="utf-8") as f:
            json.dump(self.logs[-100:], f, indent=2, ensure_ascii=False)  # Keep last 100 logs
    
    def log_execution(self, script_name: str, status: str, output: str = "", error: str = ""):
        """Log execution result."""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "script": script_name,
            "status": status,
            "output": output[-500:] if output else "",  # Last 500 chars
            "error": error[-500:] if error else ""
        }
        self.logs.append(log_entry)
        self.save_logs()
    
    def run_script(self, script_name: str) -> Dict[str, Any]:
        """Execute a script and return result."""
        script_path = self.base_dir / script_name
        
        if not script_path.exists():
            return {
                "status": "ERROR",
                "error": f"Script not found: {script_name}"
            }
        
        try:
            # Set UTF-8 encoding
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            
            result = subprocess.run(
                [sys.executable, str(script_path)],
                capture_output=True,
                text=True,
                timeout=7200,  # 2 hour timeout
                env=env,
                encoding='utf-8',
                errors='replace'
            )
            
            if result.returncode == 0:
                self.log_execution(script_name, "SUCCESS", result.stdout)
                return {
                    "status": "SUCCESS",
                    "output": result.stdout[-1000:]
                }
            else:
                self.log_execution(script_name, "FAILED", result.stdout, result.stderr)
                return {
                    "status": "FAILED",
                    "error": result.stderr[-1000:]
                }
        
        except subprocess.TimeoutExpired:
            self.log_execution(script_name, "TIMEOUT", "", "Execution exceeded 2 hours")
            return {
                "status": "TIMEOUT",
                "error": "Execution exceeded 2 hours"
            }
        
        except Exception as e:
            self.log_execution(script_name, "ERROR", "", str(e))
            return {
                "status": "ERROR",
                "error": str(e)
            }
    
    def execute_scheduled_tasks(self):
        """Execute all scheduled tasks."""
        if not self.config.get("enabled", True):
            print("⏸️  Scheduler is disabled")
            return
        
        print(f"\n{'='*80}")
        print(f"🕐 SCHEDULED EXECUTION - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*80}")
        
        scripts = self.config.get("scripts_to_run", [])
        results = []
        
        for script_name in scripts:
            print(f"\n🚀 Executing: {script_name}")
            result = self.run_script(script_name)
            results.append({
                "script": script_name,
                **result
            })
            
            # Retry on failure if configured
            if result["status"] != "SUCCESS" and self.config.get("retry_on_failure", True):
                max_retries = self.config.get("max_retries", 3)
                for attempt in range(1, max_retries + 1):
                    print(f"🔄 Retry attempt {attempt}/{max_retries}...")
                    time.sleep(60)  # Wait 1 minute before retry
                    result = self.run_script(script_name)
                    if result["status"] == "SUCCESS":
                        break
        
        # Send notifications if configured
        if self.config.get("notifications", {}).get("enabled", False):
            self.send_notifications(results)
        
        print(f"\n{'='*80}")
        print("✅ Scheduled execution complete")
        print(f"{'='*80}\n")
        
        return results
    
    def send_notifications(self, results: list):
        """Send notifications about execution results."""
        notifications = self.config.get("notifications", {})
        
        # Email notification (placeholder - would need email library)
        if notifications.get("email"):
            print(f"📧 Email notification would be sent to: {notifications['email']}")
        
        # Webhook notification (placeholder - would need requests library)
        if notifications.get("webhook"):
            print(f"🔗 Webhook notification would be sent to: {notifications['webhook']}")
    
    def setup_schedule(self):
        """Setup schedule based on configuration."""
        schedule_type = self.config.get("schedule_type", "daily")
        schedule_time = self.config.get("schedule_time", "02:00")
        
        if schedule_type == "daily":
            schedule.every().day.at(schedule_time).do(self.execute_scheduled_tasks)
            print(f"📅 Scheduled daily execution at {schedule_time}")
        
        elif schedule_type == "weekly":
            schedule_day = self.config.get("schedule_day", "monday").lower()
            getattr(schedule.every(), schedule_day).at(schedule_time).do(self.execute_scheduled_tasks)
            print(f"📅 Scheduled weekly execution on {schedule_day} at {schedule_time}")
        
        elif schedule_type == "hourly":
            schedule.every().hour.do(self.execute_scheduled_tasks)
            print(f"📅 Scheduled hourly execution")
        
        elif schedule_type == "custom":
            # Custom cron-like schedule would go here
            print(f"📅 Custom schedule configured")
    
    def run_scheduler(self):
        """Run the scheduler continuously."""
        if not self.config.get("enabled", True):
            print("⏸️  Scheduler is disabled. Enable it in config to run.")
            return
        
        self.setup_schedule()
        
        print("\n" + "="*80)
        print("🔄 AUTOMATED SCHEDULER STARTED")
        print("="*80)
        print(f"Next execution: {schedule.next_run()}")
        print("Press Ctrl+C to stop")
        print("="*80 + "\n")
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            print("\n\n⏹️  Scheduler stopped by user")
    
    def run_once(self):
        """Run scheduled tasks once (for testing)."""
        return self.execute_scheduled_tasks()


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='ML Market Intelligence Automated Scheduler')
    parser.add_argument('--once', action='store_true', help='Run once instead of scheduling')
    parser.add_argument('--config', type=str, help='Path to config file')
    
    args = parser.parse_args()
    
    scheduler = AutomatedScheduler(config_path=args.config)
    
    if args.once:
        scheduler.run_once()
    else:
        scheduler.run_scheduler()






































