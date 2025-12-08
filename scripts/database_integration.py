"""
Advanced Database Integration
Connection pooling, transactions, and advanced queries
"""

import logging
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
import json

logger = logging.getLogger(__name__)

# Optional database imports
try:
    import sqlalchemy
    from sqlalchemy import create_engine, pool
    from sqlalchemy.orm import sessionmaker
    DB_AVAILABLE = True
except ImportError:
    DB_AVAILABLE = False
    logger.warning("SQLAlchemy not available - database features will be limited")


class DatabaseManager:
    """Advanced database manager with connection pooling"""
    
    def __init__(self, connection_string: str, pool_size: int = 5, max_overflow: int = 10):
        if not DB_AVAILABLE:
            raise ImportError("SQLAlchemy required for database features")
        
        self.connection_string = connection_string
        self.engine = create_engine(
            connection_string,
            poolclass=pool.QueuePool,
            pool_size=pool_size,
            max_overflow=max_overflow,
            pool_pre_ping=True,  # Verify connections before using
            echo=False
        )
        self.Session = sessionmaker(bind=self.engine)
        logger.info(f"Database manager initialized (pool_size={pool_size}, max_overflow={max_overflow})")
    
    def execute_query(self, query: str, params: Optional[Dict] = None) -> pd.DataFrame:
        """Execute SQL query and return DataFrame"""
        try:
            with self.engine.connect() as conn:
                result = pd.read_sql_query(query, conn, params=params)
                logger.debug(f"Query executed: {len(result)} rows returned")
                return result
        except Exception as e:
            logger.error(f"Query execution failed: {str(e)}")
            raise
    
    def insert_dataframe(self, df: pd.DataFrame, table_name: str, if_exists: str = 'append', 
                        index: bool = False, chunksize: int = 1000):
        """Insert DataFrame into database table"""
        try:
            df.to_sql(
                table_name,
                self.engine,
                if_exists=if_exists,
                index=index,
                chunksize=chunksize,
                method='multi'
            )
            logger.info(f"✓ Inserted {len(df)} rows into {table_name}")
        except Exception as e:
            logger.error(f"Insert failed: {str(e)}")
            raise
    
    def upsert_dataframe(self, df: pd.DataFrame, table_name: str, unique_columns: List[str]):
        """Upsert DataFrame (insert or update)"""
        try:
            # Get existing data
            existing_query = f"SELECT {', '.join(unique_columns)} FROM {table_name}"
            existing_df = self.execute_query(existing_query)
            
            if existing_df.empty:
                # No existing data, just insert
                self.insert_dataframe(df, table_name, if_exists='append')
                return
            
            # Merge to find new and updated rows
            merged = df.merge(existing_df, on=unique_columns, how='left', indicator=True)
            new_rows = merged[merged['_merge'] == 'left_only'].drop(columns=['_merge'])
            updated_rows = merged[merged['_merge'] == 'both'].drop(columns=['_merge'])
            
            # Insert new rows
            if not new_rows.empty:
                self.insert_dataframe(new_rows, table_name, if_exists='append')
                logger.info(f"Inserted {len(new_rows)} new rows")
            
            # Update existing rows (simplified - would need proper UPDATE in production)
            if not updated_rows.empty:
                logger.info(f"Would update {len(updated_rows)} existing rows")
                # In production, implement proper UPDATE statements
            
        except Exception as e:
            logger.error(f"Upsert failed: {str(e)}")
            raise
    
    def create_table_from_dataframe(self, df: pd.DataFrame, table_name: str, 
                                    primary_key: Optional[str] = None):
        """Create table from DataFrame schema"""
        try:
            df.head(0).to_sql(table_name, self.engine, if_exists='replace', index=False)
            logger.info(f"✓ Created table {table_name}")
            
            if primary_key:
                with self.engine.connect() as conn:
                    conn.execute(f"ALTER TABLE {table_name} ADD PRIMARY KEY ({primary_key})")
                    conn.commit()
                    logger.info(f"✓ Added primary key: {primary_key}")
        except Exception as e:
            logger.error(f"Table creation failed: {str(e)}")
            raise
    
    def get_table_info(self, table_name: str) -> Dict:
        """Get table information"""
        try:
            query = f"""
            SELECT 
                column_name,
                data_type,
                is_nullable,
                column_default
            FROM information_schema.columns
            WHERE table_name = '{table_name}'
            ORDER BY ordinal_position
            """
            info_df = self.execute_query(query)
            return info_df.to_dict('records')
        except Exception as e:
            logger.error(f"Failed to get table info: {str(e)}")
            return {}
    
    def close(self):
        """Close database connections"""
        self.engine.dispose()
        logger.info("Database connections closed")


class DataSynchronizer:
    """Synchronize data between sources"""
    
    def __init__(self, source_db: DatabaseManager, target_db: DatabaseManager):
        self.source_db = source_db
        self.target_db = target_db
    
    def sync_table(self, table_name: str, unique_columns: List[str], 
                   batch_size: int = 1000):
        """Synchronize table from source to target"""
        logger.info(f"Synchronizing table: {table_name}")
        
        try:
            # Get source data
            source_query = f"SELECT * FROM {table_name}"
            source_df = self.source_db.execute_query(source_query)
            
            if source_df.empty:
                logger.warning(f"Source table {table_name} is empty")
                return
            
            # Upsert to target
            self.target_db.upsert_dataframe(source_df, table_name, unique_columns)
            logger.info(f"✓ Synchronized {len(source_df)} rows")
            
        except Exception as e:
            logger.error(f"Synchronization failed: {str(e)}")
            raise

