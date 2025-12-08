"""
ML Market Intelligence - Master Execution Script
Executes all phases, reports, analyses, and expansions in sequence.
"""

import sys
import os
import subprocess
import json
from datetime import datetime
from pathlib import Path

# Fix encoding for Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
    os.environ['PYTHONIOENCODING'] = 'utf-8'

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

class MasterPipelineExecutor:
    """Master executor for all ML Market Intelligence pipeline components."""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.output_dir = project_root / "data" / "ml_market_intelligence"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.results = {
            "execution_timestamp": datetime.now().isoformat(),
            "phases": {},
            "reports": {},
            "analyses": {},
            "expansions": {},
            "status": "IN_PROGRESS"
        }
    
    def run_script(self, script_name, description):
        """Execute a Python script and capture results."""
        print(f"\n{'='*80}")
        print(f"🚀 {description}")
        print(f"{'='*80}")
        
        script_path = self.base_dir / script_name
        
        if not script_path.exists():
            print(f"⚠️  Script not found: {script_name}")
            return {"status": "SKIPPED", "reason": "Script not found"}
        
        try:
            # Set UTF-8 encoding for subprocess
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            
            result = subprocess.run(
                [sys.executable, str(script_path)],
                capture_output=True,
                text=True,
                timeout=3600,  # 1 hour timeout
                env=env,
                encoding='utf-8',
                errors='replace'
            )
            
            if result.returncode == 0:
                print(f"✅ {description} - SUCCESS")
                if result.stdout:
                    print(result.stdout[-500:])  # Last 500 chars
                return {"status": "SUCCESS", "output": result.stdout[-500:]}
            else:
                print(f"❌ {description} - FAILED")
                if result.stderr:
                    print(result.stderr[-500:])
                return {"status": "FAILED", "error": result.stderr[-500:]}
        
        except subprocess.TimeoutExpired:
            print(f"⏱️  {description} - TIMEOUT")
            return {"status": "TIMEOUT", "error": "Execution exceeded 1 hour"}
        
        except Exception as e:
            print(f"❌ {description} - ERROR: {str(e)}")
            return {"status": "ERROR", "error": str(e)}
    
    def execute_phases(self):
        """Execute all phase scripts (0-5)."""
        print("\n" + "="*80)
        print("📊 EXECUTING PHASES 0-5")
        print("="*80)
        
        phases = [
            ("phase_0_setup.py", "Phase 0: Setup and Validation"),
            ("phase_1_mvp.py", "Phase 1: MVP - Critical Datasets"),
            ("phase_2_expansion.py", "Phase 2: Expansion - High Priority Datasets"),
            ("phase_3_complete.py", "Phase 3: Complete - All 48 Datasets"),
            ("phase_4_reports.py", "Phase 4: Market Intelligence and Reports"),
            ("phase_5_optimization.py", "Phase 5: Optimization and Deployment")
        ]
        
        for script_name, description in phases:
            result = self.run_script(script_name, description)
            phase_num = script_name.split("_")[1]
            self.results["phases"][f"phase_{phase_num}"] = result
    
    def execute_reports(self):
        """Execute all report generation scripts."""
        print("\n" + "="*80)
        print("📋 EXECUTING REPORT GENERATION")
        print("="*80)
        
        reports = [
            ("generate_custom_technical_report.py", "Custom Technical Report"),
            ("generate_phase_specific_reports.py", "Phase-Specific Reports"),
            ("phase_4_reports.py", "Phase 4 Reports (if not already run)")
        ]
        
        for script_name, description in reports:
            result = self.run_script(script_name, description)
            self.results["reports"][script_name] = result
    
    def execute_analyses(self):
        """Execute all analysis scripts."""
        print("\n" + "="*80)
        print("🔬 EXECUTING DEEP ANALYSES")
        print("="*80)
        
        analyses = [
            ("generate_deep_phase_analysis.py", "Deep Phase Analysis"),
            ("generate_advanced_analysis.py", "Advanced Analysis"),
            ("generate_model_benchmarking.py", "Model Benchmarking"),
            ("generate_strategic_recommendations.py", "Strategic Recommendations"),
        ]
        
        for script_name, description in analyses:
            result = self.run_script(script_name, description)
            self.results["analyses"][script_name] = result
    
    def execute_storytelling(self):
        """Execute data storytelling scripts."""
        print("\n" + "="*80)
        print("📖 EXECUTING DATA STORYTELLING")
        print("="*80)
        
        storytelling = [
            ("generate_data_storytelling.py", "Data Storytelling Reports"),
            ("enhance_all_reports_with_visualizations.py", "Enhanced Reports with Visualizations"),
        ]
        
        for script_name, description in storytelling:
            result = self.run_script(script_name, description)
            self.results["reports"][script_name] = result
    
    def execute_expansions(self):
        """Execute expansion scripts (dashboard, alerts, etc.)."""
        print("\n" + "="*80)
        print("🚀 EXECUTING EXPANSION FEATURES")
        print("="*80)
        
        expansions = [
            ("generate_interactive_dashboard.py", "Interactive HTML Dashboard"),
            ("generate_alerts_system.py", "Alerts and Monitoring System"),
        ]
        
        for script_name, description in expansions:
            result = self.run_script(script_name, description)
            self.results["expansions"][script_name] = result
    
    def execute_indexing(self):
        """Create comprehensive index."""
        print("\n" + "="*80)
        print("📑 CREATING COMPREHENSIVE INDEX")
        print("="*80)
        
        result = self.run_script("create_comprehensive_index.py", "Comprehensive Index")
        self.results["reports"]["index"] = result
    
    def generate_summary(self):
        """Generate execution summary."""
        print("\n" + "="*80)
        print("📊 GENERATING EXECUTION SUMMARY")
        print("="*80)
        
        total_tasks = 0
        successful_tasks = 0
        failed_tasks = 0
        skipped_tasks = 0
        
        for category in ["phases", "reports", "analyses", "expansions"]:
            for task_name, result in self.results.get(category, {}).items():
                total_tasks += 1
                if result.get("status") == "SUCCESS":
                    successful_tasks += 1
                elif result.get("status") == "SKIPPED":
                    skipped_tasks += 1
                else:
                    failed_tasks += 1
        
        self.results["summary"] = {
            "total_tasks": total_tasks,
            "successful": successful_tasks,
            "failed": failed_tasks,
            "skipped": skipped_tasks,
            "success_rate": f"{(successful_tasks/total_tasks*100):.1f}%" if total_tasks > 0 else "0%"
        }
        
        self.results["status"] = "COMPLETED" if failed_tasks == 0 else "COMPLETED_WITH_ERRORS"
        
        # Save results
        results_file = self.output_dir / "master_execution_results.json"
        with open(results_file, "w", encoding="utf-8") as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        
        # Print summary
        print(f"\n{'='*80}")
        print("📊 EXECUTION SUMMARY")
        print(f"{'='*80}")
        print(f"Total Tasks: {total_tasks}")
        print(f"✅ Successful: {successful_tasks}")
        print(f"❌ Failed: {failed_tasks}")
        print(f"⏭️  Skipped: {skipped_tasks}")
        print(f"📈 Success Rate: {self.results['summary']['success_rate']}")
        print(f"\n📁 Results saved to: {results_file}")
        
        return self.results
    
    def run_all(self):
        """Execute entire pipeline."""
        print("\n" + "="*80)
        print("🚀 ML MARKET INTELLIGENCE - MASTER PIPELINE EXECUTION")
        print("="*80)
        print(f"Start Time: {self.results['execution_timestamp']}")
        
        try:
            # Execute in order
            self.execute_phases()
            self.execute_reports()
            self.execute_analyses()
            self.execute_storytelling()
            self.execute_expansions()
            self.execute_indexing()
            
            # Generate summary
            self.generate_summary()
            
            print("\n" + "="*80)
            print("🎉 MASTER PIPELINE EXECUTION COMPLETE!")
            print("="*80)
            
        except KeyboardInterrupt:
            print("\n⚠️  Execution interrupted by user")
            self.results["status"] = "INTERRUPTED"
            self.generate_summary()
        
        except Exception as e:
            print(f"\n❌ Fatal error: {str(e)}")
            self.results["status"] = "FATAL_ERROR"
            self.results["fatal_error"] = str(e)
            self.generate_summary()
            raise


if __name__ == '__main__':
    executor = MasterPipelineExecutor()
    executor.run_all()

