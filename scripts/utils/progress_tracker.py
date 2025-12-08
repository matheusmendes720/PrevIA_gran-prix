"""
Progress Tracking and Checkpoint Utilities
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
import pandas as pd

logger = logging.getLogger(__name__)


class ProgressTracker:
    """Track progress and save checkpoints"""
    
    def __init__(self, checkpoint_dir: Path):
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        self.checkpoint_file = self.checkpoint_dir / "progress_checkpoint.json"
        self.progress = self._load_checkpoint()
    
    def _load_checkpoint(self) -> Dict[str, Any]:
        """Load existing checkpoint"""
        if self.checkpoint_file.exists():
            try:
                with open(self.checkpoint_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Could not load checkpoint: {str(e)}")
        return {
            'started_at': datetime.now().isoformat(),
            'steps_completed': [],
            'steps_failed': [],
            'checkpoints': {}
        }
    
    def save_checkpoint(self, step_name: str, data: Any, metadata: Optional[Dict] = None):
        """Save checkpoint for a step"""
        try:
            checkpoint_data = {
                'timestamp': datetime.now().isoformat(),
                'data': str(data) if not isinstance(data, (dict, list, pd.DataFrame)) else 'saved',
                'metadata': metadata or {}
            }
            
            self.progress['checkpoints'][step_name] = checkpoint_data
            
            # Save DataFrame separately if needed
            if isinstance(data, pd.DataFrame) and not data.empty:
                checkpoint_path = self.checkpoint_dir / f"{step_name}_checkpoint.csv"
                data.to_csv(checkpoint_path, index=False)
                checkpoint_data['data_file'] = str(checkpoint_path)
            
            # Save progress
            with open(self.checkpoint_file, 'w') as f:
                json.dump(self.progress, f, indent=2, default=str)
            
            logger.info(f"✓ Checkpoint saved: {step_name}")
            
        except Exception as e:
            logger.error(f"Failed to save checkpoint for {step_name}: {str(e)}")
    
    def load_checkpoint_data(self, step_name: str) -> Optional[pd.DataFrame]:
        """Load checkpoint data for a step"""
        if step_name in self.progress.get('checkpoints', {}):
            checkpoint = self.progress['checkpoints'][step_name]
            if 'data_file' in checkpoint:
                try:
                    return pd.read_csv(checkpoint['data_file'])
                except Exception as e:
                    logger.warning(f"Could not load checkpoint data for {step_name}: {str(e)}")
        return None
    
    def mark_step_completed(self, step_name: str):
        """Mark a step as completed"""
        if step_name not in self.progress['steps_completed']:
            self.progress['steps_completed'].append(step_name)
        if step_name in self.progress.get('steps_failed', []):
            self.progress['steps_failed'].remove(step_name)
        self._save_progress()
    
    def mark_step_failed(self, step_name: str, error: str):
        """Mark a step as failed"""
        if step_name not in self.progress.get('steps_failed', []):
            self.progress.setdefault('steps_failed', []).append({
                'step': step_name,
                'error': error,
                'timestamp': datetime.now().isoformat()
            })
        self._save_progress()
    
    def is_step_completed(self, step_name: str) -> bool:
        """Check if a step is completed"""
        return step_name in self.progress.get('steps_completed', [])
    
    def _save_progress(self):
        """Save progress to file"""
        try:
            self.progress['last_updated'] = datetime.now().isoformat()
            with open(self.checkpoint_file, 'w') as f:
                json.dump(self.progress, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Failed to save progress: {str(e)}")
    
    def get_progress_summary(self) -> Dict[str, Any]:
        """Get progress summary"""
        return {
            'started_at': self.progress.get('started_at'),
            'last_updated': self.progress.get('last_updated'),
            'steps_completed': len(self.progress.get('steps_completed', [])),
            'steps_failed': len(self.progress.get('steps_failed', [])),
            'completed_steps': self.progress.get('steps_completed', []),
            'failed_steps': self.progress.get('steps_failed', [])
        }

