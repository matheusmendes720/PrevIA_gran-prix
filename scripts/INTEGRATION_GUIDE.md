# Integration Guide - Tower Location System

## Overview

This guide shows how to integrate the tower location system into your applications, workflows, and systems.

---

## Integration Methods

### 1. Python Library Integration

**Use the system as a Python library:**

```python
from scripts.extract_tower_locations import TowerLocationExtractor
from scripts.advanced_features import AdvancedAnalytics

# Extract towers
extractor = TowerLocationExtractor()
towers_df = extractor.consolidate_all_locations()

# Analyze
analytics = AdvancedAnalytics(towers_df)
insights = analytics.generate_insights_report()
hotspots = analytics.identify_hotspots(top_n=10)
```

### 2. REST API Integration

**Start API server:**
```bash
python scripts/api_endpoints.py
```

**Use from any language:**
```python
import requests

# Get towers
response = requests.get('http://localhost:5000/api/towers?region=Southeast&limit=100')
towers = response.json()

# Get analytics
response = requests.get('http://localhost:5000/api/analytics')
analytics = response.json()

# Get health
response = requests.get('http://localhost:5000/api/health')
health = response.json()
```

**API Endpoints:**
- `GET /api/towers` - Get all towers (with filters)
- `GET /api/towers/<id>` - Get specific tower
- `GET /api/analytics` - Get analytics
- `GET /api/health` - Get system health
- `GET /api/stats` - Get statistics
- `GET /api/coverage-gaps` - Get coverage gaps

### 3. Database Integration

**Export to SQLite:**
```python
from scripts.data_export_manager import AdvancedExportManager

export_manager = AdvancedExportManager(towers_df, output_dir)
db_path = export_manager.export_to_sqlite('towers.db')
```

**Query from database:**
```python
import sqlite3
import pandas as pd

conn = sqlite3.connect('towers.db')
df = pd.read_sql_query("SELECT * FROM towers WHERE region = 'Southeast'", conn)
conn.close()
```

### 4. Batch Processing Integration

**Process large datasets:**
```python
from scripts.batch_processor import BatchProcessor

processor = BatchProcessor(batch_size=1000)
processed_df = processor.process_in_batches(large_df, your_processing_function)
```

### 5. Monitoring Integration

**Integrate monitoring:**
```python
from scripts.monitoring_dashboard import SystemMonitor
from scripts.data_health_monitor import DataHealthMonitor

monitor = SystemMonitor(log_dir)
monitor.record_execution(execution_data)

health_monitor = DataHealthMonitor(data_dir)
health_report = health_monitor.generate_health_report(towers_df)
```

---

## Use Cases

### Use Case 1: Web Application
- Use REST API endpoints
- Real-time data access
- JSON responses

### Use Case 2: Data Pipeline
- Use as Python library
- Batch processing
- Database export

### Use Case 3: Analytics Dashboard
- Load exported data
- Use analytics reports
- Display visualizations

### Use Case 4: Scheduled Jobs
- Use deployment automation
- Scheduled execution
- Automated monitoring

---

## See `integration_examples.py` for complete examples!

