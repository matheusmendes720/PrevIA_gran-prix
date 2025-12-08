"""
Advanced Data Export Manager
Handles all export formats with optimizations and customizations
"""

import logging
import pandas as pd
import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class AdvancedExportManager:
    """Advanced export manager with format-specific optimizations"""
    
    def __init__(self, df: pd.DataFrame, output_dir: Path):
        self.df = df
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def export_to_csv_optimized(self, filename: str, compression: Optional[str] = None) -> Path:
        """Export to CSV with optional compression"""
        filepath = self.output_dir / filename
        
        if compression == 'gzip':
            filepath = filepath.with_suffix('.csv.gz')
            self.df.to_csv(filepath, index=False, compression='gzip', encoding='utf-8')
        elif compression == 'zip':
            filepath = filepath.with_suffix('.csv.zip')
            self.df.to_csv(filepath, index=False, compression='zip', encoding='utf-8')
        else:
            self.df.to_csv(filepath, index=False, encoding='utf-8')
        
        logger.info(f"✓ CSV exported: {filepath}")
        return filepath
    
    def export_to_parquet_optimized(self, filename: str, compression: str = 'snappy') -> Path:
        """Export to Parquet with optimization"""
        filepath = self.output_dir / filename
        if not filepath.suffix == '.parquet':
            filepath = filepath.with_suffix('.parquet')
        
        try:
            self.df.to_parquet(
                filepath,
                compression=compression,
                index=False,
                engine='pyarrow'
            )
            logger.info(f"✓ Parquet exported: {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"Parquet export failed: {str(e)}")
            raise
    
    def export_to_json_lines(self, filename: str) -> Path:
        """Export to JSON Lines format (one JSON object per line)"""
        filepath = self.output_dir / filename
        if not filepath.suffix == '.jsonl':
            filepath = filepath.with_suffix('.jsonl')
        
        with open(filepath, 'w', encoding='utf-8') as f:
            for _, row in self.df.iterrows():
                json.dump(row.to_dict(), f, ensure_ascii=False, default=str)
                f.write('\n')
        
        logger.info(f"✓ JSON Lines exported: {filepath}")
        return filepath
    
    def export_to_sqlite(self, filename: str, table_name: str = 'towers') -> Path:
        """Export to SQLite database"""
        filepath = self.output_dir / filename
        if not filepath.suffix == '.db':
            filepath = filepath.with_suffix('.db')
        
        try:
            import sqlite3
            
            conn = sqlite3.connect(filepath)
            self.df.to_sql(table_name, conn, if_exists='replace', index=False)
            conn.close()
            
            logger.info(f"✓ SQLite exported: {filepath} (table: {table_name})")
            return filepath
        except Exception as e:
            logger.error(f"SQLite export failed: {str(e)}")
            raise
    
    def export_to_hdf5(self, filename: str, key: str = 'towers') -> Path:
        """Export to HDF5 format (efficient for large datasets)"""
        filepath = self.output_dir / filename
        if not filepath.suffix == '.h5':
            filepath = filepath.with_suffix('.h5')
        
        try:
            self.df.to_hdf(filepath, key=key, mode='w', format='table')
            logger.info(f"✓ HDF5 exported: {filepath} (key: {key})")
            return filepath
        except Exception as e:
            logger.error(f"HDF5 export failed: {str(e)}")
            raise
    
    def export_all_formats_advanced(self, base_name: str = "tower_inventory") -> Dict[str, Path]:
        """Export to all advanced formats"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        exports = {}
        
        # Standard formats
        exports['csv'] = self.export_to_csv_optimized(f"{base_name}_{timestamp}.csv")
        exports['csv_gzip'] = self.export_to_csv_optimized(f"{base_name}_{timestamp}.csv", compression='gzip')
        
        # Efficient formats
        try:
            exports['parquet'] = self.export_to_parquet_optimized(f"{base_name}_{timestamp}.parquet")
        except:
            pass
        
        # Database formats
        try:
            exports['sqlite'] = self.export_to_sqlite(f"{base_name}_{timestamp}.db")
        except:
            pass
        
        try:
            exports['hdf5'] = self.export_to_hdf5(f"{base_name}_{timestamp}.h5")
        except:
            pass
        
        # JSON formats
        exports['jsonl'] = self.export_to_json_lines(f"{base_name}_{timestamp}.jsonl")
        
        logger.info(f"✓ Exported to {len(exports)} advanced formats")
        return exports

