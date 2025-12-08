"""
Data Backup Manager
Manages backups and versioning of tower location data
"""

import logging
import shutil
import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import pandas as pd

logger = logging.getLogger(__name__)


class BackupManager:
    """Manage data backups and versioning"""
    
    def __init__(self, backup_dir: Path, retention_days: int = 30):
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        self.retention_days = retention_days
        self.backup_manifest_file = self.backup_dir / "backup_manifest.json"
        self.manifest = self._load_manifest()
    
    def _load_manifest(self) -> Dict:
        """Load backup manifest"""
        if self.backup_manifest_file.exists():
            try:
                with open(self.backup_manifest_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return {'backups': []}
    
    def _save_manifest(self):
        """Save backup manifest"""
        try:
            with open(self.backup_manifest_file, 'w') as f:
                json.dump(self.manifest, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Failed to save manifest: {str(e)}")
    
    def create_backup(self, source_file: Path, backup_name: Optional[str] = None) -> Path:
        """Create backup of a file"""
        if not source_file.exists():
            logger.warning(f"Source file not found: {source_file}")
            return None
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_name = backup_name or f"{source_file.stem}_{timestamp}{source_file.suffix}"
        backup_path = self.backup_dir / backup_name
        
        try:
            shutil.copy2(source_file, backup_path)
            
            # Record in manifest
            backup_record = {
                'source': str(source_file),
                'backup': str(backup_path),
                'timestamp': datetime.now().isoformat(),
                'size_bytes': backup_path.stat().st_size
            }
            self.manifest['backups'].append(backup_record)
            self._save_manifest()
            
            logger.info(f"✓ Backup created: {backup_path}")
            return backup_path
            
        except Exception as e:
            logger.error(f"Backup failed: {str(e)}")
            return None
    
    def restore_backup(self, backup_name: str, target_path: Path) -> bool:
        """Restore from backup"""
        backup_path = self.backup_dir / backup_name
        
        if not backup_path.exists():
            logger.error(f"Backup not found: {backup_path}")
            return False
        
        try:
            shutil.copy2(backup_path, target_path)
            logger.info(f"✓ Restored from backup: {backup_name} -> {target_path}")
            return True
        except Exception as e:
            logger.error(f"Restore failed: {str(e)}")
            return False
    
    def cleanup_old_backups(self):
        """Remove backups older than retention period"""
        cutoff_date = datetime.now() - timedelta(days=self.retention_days)
        
        backups_to_remove = []
        for backup_record in self.manifest.get('backups', []):
            backup_timestamp = datetime.fromisoformat(backup_record['timestamp'])
            if backup_timestamp < cutoff_date:
                backup_path = Path(backup_record['backup'])
                if backup_path.exists():
                    backups_to_remove.append((backup_record, backup_path))
        
        for backup_record, backup_path in backups_to_remove:
            try:
                backup_path.unlink()
                self.manifest['backups'].remove(backup_record)
                logger.info(f"Removed old backup: {backup_path.name}")
            except Exception as e:
                logger.error(f"Failed to remove backup {backup_path.name}: {str(e)}")
        
        self._save_manifest()
        logger.info(f"✓ Cleanup complete: {len(backups_to_remove)} old backups removed")
    
    def list_backups(self) -> List[Dict]:
        """List all backups"""
        return self.manifest.get('backups', [])

