"""
Configuration Manager
Centralized configuration management for tower location system
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class TowerSystemConfig:
    """System configuration dataclass"""
    # Paths
    project_root: Path
    data_dir: Path
    output_dir: Path
    checkpoint_dir: Path
    research_dir: Path
    
    # Timeouts (seconds)
    timeout_load_towers: int = 300
    timeout_fetch_external: int = 600
    timeout_match_sources: int = 900
    timeout_identify_gaps: int = 1800
    timeout_enrich_locations: int = 1200
    timeout_validate_data: int = 600
    timeout_generate_reports: int = 1800
    
    # Processing
    batch_size: int = 1000
    enable_optimization: bool = True
    enable_parallel_processing: bool = False
    num_workers: int = 4
    
    # Data Sources
    anatel_enabled: bool = True
    opencellid_enabled: bool = True
    web_scraping_enabled: bool = False
    research_integration_enabled: bool = True
    
    # Export
    export_formats: list = None
    export_compression: Optional[str] = None
    
    # Validation
    duplicate_threshold_meters: float = 10.0
    expected_tower_count: int = 18000
    quality_score_threshold: float = 90.0
    
    # Monitoring
    enable_monitoring: bool = True
    enable_health_checks: bool = True
    dashboard_enabled: bool = True
    
    def __post_init__(self):
        if self.export_formats is None:
            self.export_formats = ['csv', 'json', 'geojson', 'excel']
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        result = asdict(self)
        # Convert Path objects to strings
        for key, value in result.items():
            if isinstance(value, Path):
                result[key] = str(value)
        return result
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'TowerSystemConfig':
        """Create from dictionary"""
        # Convert string paths back to Path objects
        path_keys = ['project_root', 'data_dir', 'output_dir', 'checkpoint_dir', 'research_dir']
        for key in path_keys:
            if key in data and isinstance(data[key], str):
                data[key] = Path(data[key])
        return cls(**data)


class ConfigManager:
    """Manage system configuration"""
    
    def __init__(self, config_file: Optional[Path] = None):
        self.config_file = config_file or Path(__file__).parent.parent / "tower_system_config.json"
        self.config = self._load_or_create_config()
    
    def _load_or_create_config(self) -> TowerSystemConfig:
        """Load existing config or create default"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    data = json.load(f)
                return TowerSystemConfig.from_dict(data)
            except Exception as e:
                logger.warning(f"Could not load config: {str(e)} - using defaults")
        
        # Create default config
        project_root = Path(__file__).parent.parent
        return TowerSystemConfig(
            project_root=project_root,
            data_dir=project_root / "data",
            output_dir=project_root / "data" / "outputs" / "tower_locations",
            checkpoint_dir=project_root / "data" / "outputs" / "tower_locations" / "checkpoints",
            research_dir=project_root / "data" / "research",
        )
    
    def save_config(self):
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config.to_dict(), f, indent=2, default=str)
            logger.info(f"✓ Configuration saved: {self.config_file}")
        except Exception as e:
            logger.error(f"Failed to save config: {str(e)}")
    
    def update_config(self, **kwargs):
        """Update configuration values"""
        for key, value in kwargs.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
            else:
                logger.warning(f"Unknown config key: {key}")
        self.save_config()
    
    def get_timeouts(self) -> Dict[str, int]:
        """Get timeout configuration"""
        return {
            'load_towers': self.config.timeout_load_towers,
            'fetch_external': self.config.timeout_fetch_external,
            'match_sources': self.config.timeout_match_sources,
            'identify_gaps': self.config.timeout_identify_gaps,
            'enrich_locations': self.config.timeout_enrich_locations,
            'validate_data': self.config.timeout_validate_data,
            'generate_reports': self.config.timeout_generate_reports,
        }


# Global config instance
_config_manager = None

def get_config() -> TowerSystemConfig:
    """Get global configuration"""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager.config

