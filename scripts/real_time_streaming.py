"""
Real-Time Data Streaming
Stream tower location data in real-time
"""

import logging
import pandas as pd
import json
from pathlib import Path
from typing import Dict, List, Optional, Callable
from datetime import datetime
import time
import threading
from queue import Queue

logger = logging.getLogger(__name__)


class RealTimeStreamer:
    """Real-time data streaming for tower locations"""
    
    def __init__(self, data_source: Callable, update_interval: int = 60):
        self.data_source = data_source
        self.update_interval = update_interval
        self.is_streaming = False
        self.stream_thread = None
        self.subscribers = []
        self.data_queue = Queue()
        self.latest_data = None
    
    def subscribe(self, callback: Callable):
        """Subscribe to data updates"""
        self.subscribers.append(callback)
        logger.info(f"New subscriber added. Total subscribers: {len(self.subscribers)}")
    
    def unsubscribe(self, callback: Callable):
        """Unsubscribe from data updates"""
        if callback in self.subscribers:
            self.subscribers.remove(callback)
            logger.info(f"Subscriber removed. Total subscribers: {len(self.subscribers)}")
    
    def _notify_subscribers(self, data: pd.DataFrame):
        """Notify all subscribers of new data"""
        for callback in self.subscribers:
            try:
                callback(data)
            except Exception as e:
                logger.error(f"Error notifying subscriber: {str(e)}")
    
    def _stream_loop(self):
        """Main streaming loop"""
        logger.info(f"Starting real-time stream (interval: {self.update_interval}s)...")
        
        while self.is_streaming:
            try:
                # Fetch latest data
                new_data = self.data_source()
                
                if new_data is not None and not new_data.empty:
                    self.latest_data = new_data
                    self.data_queue.put(new_data)
                    self._notify_subscribers(new_data)
                    logger.debug(f"Streamed {len(new_data)} records")
                
                # Wait for next interval
                time.sleep(self.update_interval)
                
            except Exception as e:
                logger.error(f"Error in stream loop: {str(e)}")
                time.sleep(self.update_interval)
    
    def start_streaming(self):
        """Start real-time streaming"""
        if self.is_streaming:
            logger.warning("Streaming already active")
            return
        
        self.is_streaming = True
        self.stream_thread = threading.Thread(target=self._stream_loop, daemon=True)
        self.stream_thread.start()
        logger.info("✓ Real-time streaming started")
    
    def stop_streaming(self):
        """Stop real-time streaming"""
        if not self.is_streaming:
            logger.warning("Streaming not active")
            return
        
        self.is_streaming = False
        if self.stream_thread:
            self.stream_thread.join(timeout=5)
        logger.info("✓ Real-time streaming stopped")
    
    def get_latest(self) -> Optional[pd.DataFrame]:
        """Get latest data"""
        return self.latest_data
    
    def get_from_queue(self, timeout: Optional[float] = None) -> Optional[pd.DataFrame]:
        """Get data from queue"""
        try:
            return self.data_queue.get(timeout=timeout)
        except:
            return None


class DataChangeDetector:
    """Detect changes in tower data"""
    
    def __init__(self):
        self.previous_state = None
        self.change_callbacks = []
    
    def detect_changes(self, current_data: pd.DataFrame) -> Dict:
        """Detect changes from previous state"""
        if self.previous_state is None:
            self.previous_state = current_data.copy()
            return {'new_towers': len(current_data), 'changed_towers': 0, 'removed_towers': 0}
        
        changes = {
            'new_towers': [],
            'changed_towers': [],
            'removed_towers': [],
        }
        
        # Detect new towers
        if 'tower_id' in current_data.columns and 'tower_id' in self.previous_state.columns:
            current_ids = set(current_data['tower_id'])
            previous_ids = set(self.previous_state['tower_id'])
            
            new_ids = current_ids - previous_ids
            removed_ids = previous_ids - current_ids
            
            changes['new_towers'] = list(new_ids)
            changes['removed_towers'] = list(removed_ids)
            
            # Detect changed towers
            common_ids = current_ids & previous_ids
            for tower_id in common_ids:
                current_row = current_data[current_data['tower_id'] == tower_id].iloc[0]
                previous_row = self.previous_state[self.previous_state['tower_id'] == tower_id].iloc[0]
                
                if not current_row.equals(previous_row):
                    changes['changed_towers'].append(tower_id)
        
        # Update previous state
        self.previous_state = current_data.copy()
        
        # Notify callbacks
        if any(changes.values()):
            for callback in self.change_callbacks:
                try:
                    callback(changes)
                except Exception as e:
                    logger.error(f"Error in change callback: {str(e)}")
        
        return changes
    
    def on_change(self, callback: Callable):
        """Register change callback"""
        self.change_callbacks.append(callback)

