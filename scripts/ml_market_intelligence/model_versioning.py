"""
ML Market Intelligence - Model Versioning System
Tracks and compares different versions of models and their performance.
"""

import sys
import os
import json
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
import hashlib

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

class ModelVersioning:
    """Model versioning and comparison system."""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.data_dir = project_root / "data" / "ml_market_intelligence"
        self.versioning_dir = self.data_dir / "model_versioning"
        self.versioning_dir.mkdir(parents=True, exist_ok=True)
        self.versions_file = self.versioning_dir / "model_versions.json"
        self.versions = self.load_versions()
    
    def load_versions(self) -> Dict[str, Any]:
        """Load model versions."""
        if self.versions_file.exists():
            try:
                with open(self.versions_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {"versions": [], "current_version": None}
        return {"versions": [], "current_version": None}
    
    def save_versions(self):
        """Save model versions."""
        with open(self.versions_file, "w", encoding="utf-8") as f:
            json.dump(self.versions, f, indent=2, ensure_ascii=False)
    
    def create_version_hash(self, model_config: Dict[str, Any]) -> str:
        """Create hash for model configuration."""
        config_str = json.dumps(model_config, sort_keys=True)
        return hashlib.md5(config_str.encode()).hexdigest()[:8]
    
    def register_version(self, model_name: str, model_config: Dict[str, Any], 
                        performance_metrics: Dict[str, float], 
                        dataset_name: str = "all") -> str:
        """Register a new model version."""
        version_id = self.create_version_hash(model_config)
        timestamp = datetime.now().isoformat()
        
        version_entry = {
            "version_id": version_id,
            "model_name": model_name,
            "dataset": dataset_name,
            "timestamp": timestamp,
            "config": model_config,
            "performance": performance_metrics,
            "is_current": False
        }
        
        # Add to versions list
        if "versions" not in self.versions:
            self.versions["versions"] = []
        
        self.versions["versions"].append(version_entry)
        self.save_versions()
        
        print(f"✅ Registered version {version_id} for {model_name}")
        return version_id
    
    def set_current_version(self, version_id: str):
        """Set a version as current."""
        # Unset all current versions
        for version in self.versions.get("versions", []):
            version["is_current"] = False
        
        # Set new current version
        for version in self.versions.get("versions", []):
            if version["version_id"] == version_id:
                version["is_current"] = True
                self.versions["current_version"] = version_id
                break
        
        self.save_versions()
        print(f"✅ Set version {version_id} as current")
    
    def get_version(self, version_id: str) -> Optional[Dict[str, Any]]:
        """Get version by ID."""
        for version in self.versions.get("versions", []):
            if version["version_id"] == version_id:
                return version
        return None
    
    def get_current_version(self, model_name: str = None) -> Optional[Dict[str, Any]]:
        """Get current version for a model."""
        current_id = self.versions.get("current_version")
        if current_id:
            version = self.get_version(current_id)
            if version and (model_name is None or version["model_name"] == model_name):
                return version
        
        # Fallback: get latest version
        versions = self.versions.get("versions", [])
        if model_name:
            versions = [v for v in versions if v["model_name"] == model_name]
        
        if versions:
            return sorted(versions, key=lambda x: x["timestamp"], reverse=True)[0]
        
        return None
    
    def compare_versions(self, version_id_1: str, version_id_2: str) -> Dict[str, Any]:
        """Compare two model versions."""
        v1 = self.get_version(version_id_1)
        v2 = self.get_version(version_id_2)
        
        if not v1 or not v2:
            return {"error": "One or both versions not found"}
        
        comparison = {
            "version_1": {
                "id": version_id_1,
                "timestamp": v1["timestamp"],
                "performance": v1["performance"]
            },
            "version_2": {
                "id": version_id_2,
                "timestamp": v2["timestamp"],
                "performance": v2["performance"]
            },
            "differences": {}
        }
        
        # Compare performance metrics
        perf1 = v1.get("performance", {})
        perf2 = v2.get("performance", {})
        
        for metric in set(list(perf1.keys()) + list(perf2.keys())):
            val1 = perf1.get(metric, 0)
            val2 = perf2.get(metric, 0)
            
            if metric in ["mape", "mae", "rmse"]:
                # Lower is better
                improvement = ((val1 - val2) / val1 * 100) if val1 > 0 else 0
                comparison["differences"][metric] = {
                    "v1": val1,
                    "v2": val2,
                    "improvement": improvement,
                    "better": "v2" if val2 < val1 else "v1"
                }
            elif metric == "r2":
                # Higher is better
                improvement = ((val2 - val1) / abs(val1) * 100) if val1 != 0 else 0
                comparison["differences"][metric] = {
                    "v1": val1,
                    "v2": val2,
                    "improvement": improvement,
                    "better": "v2" if val2 > val1 else "v1"
                }
        
        return comparison
    
    def get_version_history(self, model_name: str = None) -> List[Dict[str, Any]]:
        """Get version history for a model."""
        versions = self.versions.get("versions", [])
        
        if model_name:
            versions = [v for v in versions if v["model_name"] == model_name]
        
        return sorted(versions, key=lambda x: x["timestamp"], reverse=True)
    
    def generate_version_report(self, output_path: Path = None):
        """Generate versioning report."""
        if output_path is None:
            output_path = self.versioning_dir / f"version_report_{datetime.now().strftime('%Y%m%d')}.md"
        
        versions = self.versions.get("versions", [])
        
        content = f"""# Model Versioning Report

**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Total Versions:** {len(versions)}  
**Current Version:** {self.versions.get('current_version', 'None')}

---

## Version Summary

"""
        
        # Group by model
        models = {}
        for version in versions:
            model_name = version["model_name"]
            if model_name not in models:
                models[model_name] = []
            models[model_name].append(version)
        
        for model_name, model_versions in models.items():
            content += f"\n### {model_name}\n\n"
            content += f"**Total Versions:** {len(model_versions)}\n\n"
            
            # Sort by timestamp
            model_versions = sorted(model_versions, key=lambda x: x["timestamp"], reverse=True)
            
            content += "| Version ID | Timestamp | MAPE | MAE | RMSE | R² | Current |\n"
            content += "|------------|-----------|------|-----|------|----|---------|\n"
            
            for version in model_versions:
                perf = version.get("performance", {})
                is_current = "✅" if version.get("is_current") else ""
                content += f"| {version['version_id']} | {version['timestamp'][:19]} | "
                content += f"{perf.get('mape', 'N/A'):.2f} | {perf.get('mae', 'N/A'):.2f} | "
                content += f"{perf.get('rmse', 'N/A'):.2f} | {perf.get('r2', 'N/A'):.4f} | {is_current} |\n"
        
        # Version comparisons
        if len(versions) >= 2:
            content += "\n---\n\n## Version Comparisons\n\n"
            
            # Compare latest two versions of each model
            for model_name, model_versions in models.items():
                if len(model_versions) >= 2:
                    model_versions = sorted(model_versions, key=lambda x: x["timestamp"], reverse=True)
                    v1 = model_versions[0]
                    v2 = model_versions[1]
                    
                    comparison = self.compare_versions(v1["version_id"], v2["version_id"])
                    
                    content += f"\n### {model_name}: {v1['version_id']} vs {v2['version_id']}\n\n"
                    
                    for metric, diff in comparison.get("differences", {}).items():
                        improvement = diff.get("improvement", 0)
                        better = diff.get("better", "")
                        content += f"- **{metric.upper()}**: "
                        content += f"{diff['v1']:.4f} → {diff['v2']:.4f} "
                        content += f"({improvement:+.2f}%, better: {better})\n"
        
        content += f"""

---

**Report Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Generated by:** ML Market Intelligence - Model Versioning System
"""
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)
        
        print(f"✅ Version report saved to: {output_path}")
        return str(output_path)


if __name__ == '__main__':
    versioning = ModelVersioning()
    
    # Example: Register a version
    # version_id = versioning.register_version(
    #     model_name="ARIMA",
    #     model_config={"order": (1, 1, 1)},
    #     performance_metrics={"mape": 10.5, "mae": 5.2, "rmse": 6.8, "r2": 0.85}
    # )
    
    # Generate report
    versioning.generate_version_report()






































