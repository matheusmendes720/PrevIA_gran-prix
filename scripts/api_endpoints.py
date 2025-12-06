"""
REST API Endpoints for Tower Location System
Provides programmatic access to tower data and analytics
"""

import logging
from flask import Flask, jsonify, request
from pathlib import Path
import pandas as pd
import json
from typing import Dict, Optional

logger = logging.getLogger(__name__)

app = Flask(__name__)

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = DATA_DIR / "outputs" / "tower_locations"


@app.route('/api/towers', methods=['GET'])
def get_towers():
    """Get all towers with optional filtering"""
    try:
        # Load latest tower inventory
        tower_files = list(OUTPUT_DIR.glob("enhanced_tower_inventory_*.csv"))
        if not tower_files:
            tower_files = list(OUTPUT_DIR.glob("complete_tower_inventory_*.csv"))
        
        if not tower_files:
            return jsonify({'error': 'No tower data found'}), 404
        
        latest_file = max(tower_files, key=lambda p: p.stat().st_mtime)
        df = pd.read_csv(latest_file)
        
        # Apply filters
        region = request.args.get('region')
        state = request.args.get('state')
        zone = request.args.get('zone')
        limit = int(request.args.get('limit', 100))
        
        if region:
            df = df[df['region'] == region]
        if state:
            df = df[df['state_code'] == state]
        if zone:
            df = df[df['maintenance_zone'] == zone]
        
        df = df.head(limit)
        
        return jsonify({
            'total': len(df),
            'towers': df.to_dict('records')
        })
    except Exception as e:
        logger.error(f"Error in get_towers: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/towers/<tower_id>', methods=['GET'])
def get_tower(tower_id: str):
    """Get specific tower by ID"""
    try:
        tower_files = list(OUTPUT_DIR.glob("enhanced_tower_inventory_*.csv"))
        if not tower_files:
            tower_files = list(OUTPUT_DIR.glob("complete_tower_inventory_*.csv"))
        
        if not tower_files:
            return jsonify({'error': 'No tower data found'}), 404
        
        latest_file = max(tower_files, key=lambda p: p.stat().st_mtime)
        df = pd.read_csv(latest_file)
        
        tower = df[df['tower_id'] == tower_id]
        if tower.empty:
            return jsonify({'error': 'Tower not found'}), 404
        
        return jsonify(tower.iloc[0].to_dict())
    except Exception as e:
        logger.error(f"Error in get_tower: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/analytics', methods=['GET'])
def get_analytics():
    """Get analytics and insights"""
    try:
        analytics_files = list(OUTPUT_DIR.glob("analytics_report_*.json"))
        if not analytics_files:
            return jsonify({'error': 'No analytics data found'}), 404
        
        latest_file = max(analytics_files, key=lambda p: p.stat().st_mtime)
        with open(latest_file, 'r') as f:
            analytics = json.load(f)
        
        return jsonify(analytics)
    except Exception as e:
        logger.error(f"Error in get_analytics: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/health', methods=['GET'])
def get_health():
    """Get system health status"""
    try:
        health_files = list(OUTPUT_DIR.glob("health_report_*.json"))
        if not health_files:
            return jsonify({'status': 'unknown', 'message': 'No health data available'})
        
        latest_file = max(health_files, key=lambda p: p.stat().st_mtime)
        with open(latest_file, 'r') as f:
            health = json.load(f)
        
        return jsonify(health['current_health'])
    except Exception as e:
        logger.error(f"Error in get_health: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get system statistics"""
    try:
        tower_files = list(OUTPUT_DIR.glob("enhanced_tower_inventory_*.csv"))
        if not tower_files:
            tower_files = list(OUTPUT_DIR.glob("complete_tower_inventory_*.csv"))
        
        if not tower_files:
            return jsonify({'error': 'No data found'}), 404
        
        latest_file = max(tower_files, key=lambda p: p.stat().st_mtime)
        df = pd.read_csv(latest_file)
        
        stats = {
            'total_towers': len(df),
            'regions': df['region'].nunique() if 'region' in df.columns else 0,
            'states': df['state_code'].nunique() if 'state_code' in df.columns else 0,
            'zones': df['maintenance_zone'].nunique() if 'maintenance_zone' in df.columns else 0,
        }
        
        if 'status' in df.columns:
            stats['status_distribution'] = df['status'].value_counts().to_dict()
        
        return jsonify(stats)
    except Exception as e:
        logger.error(f"Error in get_stats: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/coverage-gaps', methods=['GET'])
def get_coverage_gaps():
    """Get coverage gap analysis"""
    try:
        gap_files = list(OUTPUT_DIR.glob("coverage_analysis_*.json"))
        if not gap_files:
            return jsonify({'error': 'No coverage analysis found'}), 404
        
        latest_file = max(gap_files, key=lambda p: p.stat().st_mtime)
        with open(latest_file, 'r') as f:
            coverage = json.load(f)
        
        return jsonify(coverage.get('coverage_gaps', {}))
    except Exception as e:
        logger.error(f"Error in get_coverage_gaps: {str(e)}")
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    logger.info("Starting Tower Location API Server...")
    logger.info("API Endpoints:")
    logger.info("  GET /api/towers - Get all towers")
    logger.info("  GET /api/towers/<id> - Get specific tower")
    logger.info("  GET /api/analytics - Get analytics")
    logger.info("  GET /api/health - Get system health")
    logger.info("  GET /api/stats - Get statistics")
    logger.info("  GET /api/coverage-gaps - Get coverage gaps")
    app.run(host='0.0.0.0', port=5000, debug=False)

