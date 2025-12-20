"""
ML Market Intelligence - Backup and Restore System
Backs up and restores pipeline results and configurations.
"""

import sys
import os
import json
import shutil
import zipfile
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

class BackupRestoreSystem:
    """Backup and restore system for ML Market Intelligence."""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.data_dir = project_root / "data" / "ml_market_intelligence"
        self.backup_dir = project_root / "data" / "ml_market_intelligence" / "backups"
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        self.metadata_file = self.backup_dir / "backup_metadata.json"
        self.metadata = self.load_metadata()
    
    def load_metadata(self) -> Dict[str, Any]:
        """Load backup metadata."""
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {"backups": []}
        return {"backups": []}
    
    def save_metadata(self):
        """Save backup metadata."""
        with open(self.metadata_file, "w", encoding="utf-8") as f:
            json.dump(self.metadata, f, indent=2, ensure_ascii=False)
    
    def create_backup(self, backup_name: str = None, include_reports: bool = True, 
                     include_data: bool = True, include_models: bool = False) -> str:
        """Create a backup of the ML Market Intelligence data."""
        if backup_name is None:
            backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        backup_path = self.backup_dir / backup_name
        backup_path.mkdir(parents=True, exist_ok=True)
        
        backup_info = {
            "name": backup_name,
            "timestamp": datetime.now().isoformat(),
            "includes": {
                "reports": include_reports,
                "data": include_data,
                "models": include_models
            },
            "files": []
        }
        
        # Backup reports
        if include_reports:
            reports_backup = backup_path / "reports"
            reports_backup.mkdir(exist_ok=True)
            
            report_dirs = [
                self.data_dir / "custom_reports",
                self.data_dir / "data_storytelling",
                self.data_dir / "benchmarking",
                self.data_dir / "strategic_recommendations",
                self.data_dir / "alerts"
            ]
            
            for report_dir in report_dirs:
                if report_dir.exists():
                    dest_dir = reports_backup / report_dir.name
                    shutil.copytree(report_dir, dest_dir, dirs_exist_ok=True)
                    backup_info["files"].append(str(dest_dir.relative_to(backup_path)))
        
        # Backup data
        if include_data:
            data_backup = backup_path / "data"
            data_backup.mkdir(exist_ok=True)
            
            data_dirs = [
                self.data_dir / "phase_1_mvp" / "reports",
                self.data_dir / "phase_2_expansion" / "reports",
                self.data_dir / "phase_3_complete" / "reports",
                self.data_dir / "phase_4_reports",
                self.data_dir / "phase_5_optimization"
            ]
            
            for data_dir in data_dirs:
                if data_dir.exists():
                    dest_dir = data_backup / data_dir.parent.name
                    shutil.copytree(data_dir, dest_dir, dirs_exist_ok=True)
                    backup_info["files"].append(str(dest_dir.relative_to(backup_path)))
        
        # Backup models (optional, can be large)
        if include_models:
            models_backup = backup_path / "models"
            models_backup.mkdir(exist_ok=True)
            
            model_dirs = [
                self.data_dir / "phase_1_mvp" / "models",
                self.data_dir / "phase_2_expansion" / "models",
                self.data_dir / "phase_3_complete" / "models"
            ]
            
            for model_dir in model_dirs:
                if model_dir.exists():
                    dest_dir = models_backup / model_dir.parent.name
                    shutil.copytree(model_dir, dest_dir, dirs_exist_ok=True)
                    backup_info["files"].append(str(dest_dir.relative_to(backup_path)))
        
        # Save backup info
        backup_info_file = backup_path / "backup_info.json"
        with open(backup_info_file, "w", encoding="utf-8") as f:
            json.dump(backup_info, f, indent=2, ensure_ascii=False)
        
        # Add to metadata
        self.metadata["backups"].append(backup_info)
        self.save_metadata()
        
        # Create zip archive
        zip_path = self.backup_dir / f"{backup_name}.zip"
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_path in backup_path.rglob("*"):
                if file_path.is_file():
                    arcname = file_path.relative_to(backup_path)
                    zipf.write(file_path, arcname)
        
        # Remove uncompressed backup
        shutil.rmtree(backup_path)
        
        print(f"✅ Backup created: {zip_path}")
        print(f"   Size: {zip_path.stat().st_size / 1024 / 1024:.2f} MB")
        print(f"   Files: {len(backup_info['files'])}")
        
        return str(zip_path)
    
    def list_backups(self) -> List[Dict[str, Any]]:
        """List all available backups."""
        backups = []
        
        for backup_info in self.metadata.get("backups", []):
            backup_name = backup_info["name"]
            zip_path = self.backup_dir / f"{backup_name}.zip"
            
            if zip_path.exists():
                backups.append({
                    "name": backup_name,
                    "timestamp": backup_info["timestamp"],
                    "size": zip_path.stat().st_size,
                    "includes": backup_info["includes"],
                    "path": str(zip_path)
                })
        
        return sorted(backups, key=lambda x: x["timestamp"], reverse=True)
    
    def restore_backup(self, backup_name: str, restore_to: Path = None):
        """Restore a backup."""
        if restore_to is None:
            restore_to = self.data_dir
        
        zip_path = self.backup_dir / f"{backup_name}.zip"
        
        if not zip_path.exists():
            raise FileNotFoundError(f"Backup not found: {backup_name}")
        
        # Extract backup
        temp_dir = self.backup_dir / f"restore_temp_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        temp_dir.mkdir(exist_ok=True)
        
        try:
            with zipfile.ZipFile(zip_path, 'r') as zipf:
                zipf.extractall(temp_dir)
            
            # Read backup info
            backup_info_file = temp_dir / "backup_info.json"
            if backup_info_file.exists():
                with open(backup_info_file, "r", encoding="utf-8") as f:
                    backup_info = json.load(f)
            else:
                backup_info = {"includes": {}}
            
            # Restore files
            if backup_info.get("includes", {}).get("reports", True):
                reports_backup = temp_dir / "reports"
                if reports_backup.exists():
                    for item in reports_backup.iterdir():
                        dest = restore_to / item.name
                        if dest.exists():
                            shutil.rmtree(dest)
                        shutil.copytree(item, dest)
            
            if backup_info.get("includes", {}).get("data", True):
                data_backup = temp_dir / "data"
                if data_backup.exists():
                    for item in data_backup.iterdir():
                        dest = restore_to / item.name / "reports"
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        if dest.exists():
                            shutil.rmtree(dest)
                        shutil.copytree(item, dest)
            
            print(f"✅ Backup restored: {backup_name}")
            print(f"   Restored to: {restore_to}")
        
        finally:
            # Cleanup temp directory
            if temp_dir.exists():
                shutil.rmtree(temp_dir)
    
    def delete_backup(self, backup_name: str):
        """Delete a backup."""
        zip_path = self.backup_dir / f"{backup_name}.zip"
        
        if zip_path.exists():
            zip_path.unlink()
            
            # Remove from metadata
            self.metadata["backups"] = [
                b for b in self.metadata["backups"] 
                if b["name"] != backup_name
            ]
            self.save_metadata()
            
            print(f"✅ Backup deleted: {backup_name}")
        else:
            print(f"⚠️  Backup not found: {backup_name}")


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='ML Market Intelligence Backup/Restore')
    parser.add_argument('action', choices=['backup', 'restore', 'list', 'delete'], 
                       help='Action to perform')
    parser.add_argument('--name', type=str, help='Backup name')
    parser.add_argument('--no-reports', action='store_true', help='Exclude reports from backup')
    parser.add_argument('--no-data', action='store_true', help='Exclude data from backup')
    parser.add_argument('--include-models', action='store_true', help='Include models in backup')
    
    args = parser.parse_args()
    
    system = BackupRestoreSystem()
    
    if args.action == 'backup':
        system.create_backup(
            backup_name=args.name,
            include_reports=not args.no_reports,
            include_data=not args.no_data,
            include_models=args.include_models
        )
    
    elif args.action == 'restore':
        if not args.name:
            print("❌ Backup name required for restore")
            sys.exit(1)
        system.restore_backup(args.name)
    
    elif args.action == 'list':
        backups = system.list_backups()
        print(f"\n📦 Available Backups ({len(backups)}):\n")
        for backup in backups:
            size_mb = backup["size"] / 1024 / 1024
            print(f"  • {backup['name']}")
            print(f"    Date: {backup['timestamp'][:19]}")
            print(f"    Size: {size_mb:.2f} MB")
            print(f"    Includes: {backup['includes']}")
            print()
    
    elif args.action == 'delete':
        if not args.name:
            print("❌ Backup name required for delete")
            sys.exit(1)
        system.delete_backup(args.name)






































