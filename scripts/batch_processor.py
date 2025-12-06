"""
Batch Processing for Large-Scale Tower Data Operations
Handles processing in chunks for memory efficiency
"""

import logging
import pandas as pd
import numpy as np
from pathlib import Path
from typing import List, Callable, Dict, Any
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class BatchProcessor:
    """Process large datasets in batches"""
    
    def __init__(self, batch_size: int = 1000):
        self.batch_size = batch_size
    
    def process_in_batches(self, df: pd.DataFrame, processor_func: Callable, 
                          progress_callback: Optional[Callable] = None) -> pd.DataFrame:
        """
        Process DataFrame in batches
        
        Args:
            df: DataFrame to process
            processor_func: Function to apply to each batch
            progress_callback: Optional callback for progress updates
            
        Returns:
            Processed DataFrame
        """
        logger.info(f"Processing {len(df)} records in batches of {self.batch_size}...")
        
        results = []
        total_batches = (len(df) // self.batch_size) + (1 if len(df) % self.batch_size > 0 else 0)
        
        for i in range(0, len(df), self.batch_size):
            batch = df.iloc[i:i+self.batch_size]
            batch_num = (i // self.batch_size) + 1
            
            try:
                processed_batch = processor_func(batch)
                results.append(processed_batch)
                
                if progress_callback:
                    progress_callback(batch_num, total_batches, len(batch))
                else:
                    logger.info(f"Processed batch {batch_num}/{total_batches} ({len(batch)} records)")
                    
            except Exception as e:
                logger.error(f"Error processing batch {batch_num}: {str(e)}")
                # Continue with next batch
                continue
        
        if results:
            combined = pd.concat(results, ignore_index=True)
            logger.info(f"✓ Batch processing complete: {len(combined)} records processed")
            return combined
        
        logger.warning("No batches processed successfully")
        return pd.DataFrame()
    
    def parallel_process(self, df: pd.DataFrame, processor_func: Callable, 
                        num_workers: int = 4) -> pd.DataFrame:
        """
        Process DataFrame in parallel batches
        
        Args:
            df: DataFrame to process
            processor_func: Function to apply to each batch
            num_workers: Number of parallel workers
            
        Returns:
            Processed DataFrame
        """
        try:
            from concurrent.futures import ThreadPoolExecutor, as_completed
            
            logger.info(f"Processing {len(df)} records in parallel ({num_workers} workers)...")
            
            # Split into batches
            batches = [df.iloc[i:i+self.batch_size] for i in range(0, len(df), self.batch_size)]
            
            results = []
            with ThreadPoolExecutor(max_workers=num_workers) as executor:
                future_to_batch = {
                    executor.submit(processor_func, batch): i 
                    for i, batch in enumerate(batches)
                }
                
                for future in as_completed(future_to_batch):
                    batch_num = future_to_batch[future]
                    try:
                        result = future.result()
                        results.append(result)
                        logger.info(f"Completed batch {batch_num + 1}/{len(batches)}")
                    except Exception as e:
                        logger.error(f"Error in batch {batch_num + 1}: {str(e)}")
            
            if results:
                combined = pd.concat(results, ignore_index=True)
                logger.info(f"✓ Parallel processing complete: {len(combined)} records")
                return combined
            
            return pd.DataFrame()
            
        except ImportError:
            logger.warning("concurrent.futures not available - falling back to sequential processing")
            return self.process_in_batches(df, processor_func)


class DataStreamer:
    """Stream large datasets for memory-efficient processing"""
    
    def __init__(self, filepath: Path, chunk_size: int = 1000):
        self.filepath = Path(filepath)
        self.chunk_size = chunk_size
    
    def stream_csv(self, processor_func: Callable) -> List[Any]:
        """Stream CSV file in chunks"""
        logger.info(f"Streaming CSV file: {self.filepath}")
        
        results = []
        chunk_num = 0
        
        try:
            for chunk in pd.read_csv(self.filepath, chunksize=self.chunk_size):
                chunk_num += 1
                try:
                    processed = processor_func(chunk)
                    results.append(processed)
                    logger.info(f"Processed chunk {chunk_num} ({len(chunk)} records)")
                except Exception as e:
                    logger.error(f"Error processing chunk {chunk_num}: {str(e)}")
            
            logger.info(f"✓ Streaming complete: {chunk_num} chunks processed")
            return results
            
        except Exception as e:
            logger.error(f"Error streaming CSV: {str(e)}")
            return []


def optimize_for_large_datasets(df: pd.DataFrame) -> pd.DataFrame:
    """Optimize DataFrame for large dataset operations"""
    logger.info("Optimizing DataFrame for large dataset operations...")
    
    # Downcast numeric types
    for col in df.select_dtypes(include=['int64']).columns:
        df[col] = pd.to_numeric(df[col], downcast='integer')
    
    for col in df.select_dtypes(include=['float64']).columns:
        df[col] = pd.to_numeric(df[col], downcast='float')
    
    # Convert strings to categories where beneficial
    for col in df.select_dtypes(include=['object']).columns:
        num_unique = df[col].nunique()
        num_total = len(df[col])
        if num_unique / num_total < 0.5:  # Less than 50% unique values
            df[col] = df[col].astype('category')
    
    logger.info("✓ DataFrame optimization complete")
    return df

