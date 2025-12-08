"""
Towers API endpoints
Serve real tower data from CSV files in the towers feature folder
"""
from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List, Dict
from pathlib import Path
import pandas as pd
import json
from datetime import datetime

router = APIRouter(prefix="/towers", tags=["towers"])

# Path to towers data folder
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent.parent.parent
TOWERS_DATA_DIR = PROJECT_ROOT / "nova-corrente-workspace" / "feature-engineering" / "bifurcation-b-frontend-ux" / "features" / "towers" / "data"


def load_latest_tower_data() -> pd.DataFrame:
    """Load the latest tower inventory CSV file"""
    tower_files = list(TOWERS_DATA_DIR.glob("complete_tower_inventory_*.csv"))
    if not tower_files:
        # Fallback to enhanced inventory
        tower_files = list(TOWERS_DATA_DIR.glob("enhanced_tower_inventory_*.csv"))
    
    if not tower_files:
        raise HTTPException(status_code=404, detail="No tower data files found")
    
    # Get the most recent file
    latest_file = max(tower_files, key=lambda p: p.stat().st_mtime)
    return pd.read_csv(latest_file)


@router.get("/")
async def get_towers(
    region: Optional[str] = Query(None, description="Filter by region"),
    state: Optional[str] = Query(None, description="Filter by state code"),
    zone: Optional[str] = Query(None, description="Filter by maintenance zone"),
    status: Optional[str] = Query(None, description="Filter by status (active, maintenance, inactive)"),
    priority: Optional[str] = Query(None, description="Filter by priority (High, Medium, Low)"),
    limit: int = Query(1000, ge=1, le=10000, description="Maximum number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
):
    """Get all towers with optional filtering"""
    try:
        df = load_latest_tower_data()
        
        # Apply filters
        if region:
            df = df[df['region'].str.contains(region, case=False, na=False)]
        if state:
            df = df[df['state_code'] == state.upper()]
        if zone:
            df = df[df['maintenance_zone'].str.contains(zone, case=False, na=False)]
        if status:
            df = df[df['status'].str.lower() == status.lower()]
        if priority:
            df = df[df['priority'].str.lower() == priority.lower()]
        
        # Pagination
        total = len(df)
        df = df.iloc[offset:offset + limit]
        
        # Convert to dict and clean NaN values
        towers = df.to_dict('records')
        for tower in towers:
            for key, value in list(tower.items()):
                if pd.isna(value):
                    tower[key] = None
        
        return {
            "towers": towers,
            "total": total,
            "limit": limit,
            "offset": offset,
            "has_more": offset + limit < total
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading tower data: {str(e)}")


@router.get("/{tower_id}")
async def get_tower(tower_id: str):
    """Get specific tower by ID"""
    try:
        df = load_latest_tower_data()
        tower = df[df['tower_id'] == tower_id]
        
        if tower.empty:
            raise HTTPException(status_code=404, detail=f"Tower {tower_id} not found")
        
        result = tower.iloc[0].to_dict()
        # Clean NaN values
        for key, value in list(result.items()):
            if pd.isna(value):
                result[key] = None
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading tower: {str(e)}")


@router.get("/stats/summary")
async def get_tower_stats():
    """Get aggregated statistics for all towers"""
    try:
        df = load_latest_tower_data()
        
        stats = {
            "total_towers": len(df),
            "by_status": df['status'].value_counts().to_dict() if 'status' in df.columns else {},
            "by_priority": df['priority'].value_counts().to_dict() if 'priority' in df.columns else {},
            "by_region": df['region'].value_counts().to_dict() if 'region' in df.columns else {},
            "by_state": df['state_code'].value_counts().to_dict() if 'state_code' in df.columns else {},
            "by_zone": df['maintenance_zone'].value_counts().to_dict() if 'maintenance_zone' in df.columns else {},
            "average_height": float(df['height_meters'].mean()) if 'height_meters' in df.columns else None,
            "average_signal_strength": float(df['signal_strength'].mean()) if 'signal_strength' in df.columns else None,
            "average_uptime": float(df['uptime_percent'].mean()) if 'uptime_percent' in df.columns else None,
        }
        
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating stats: {str(e)}")


@router.get("/stats/by-region")
async def get_stats_by_region():
    """Get statistics grouped by region"""
    try:
        df = load_latest_tower_data()
        
        if 'region' not in df.columns:
            raise HTTPException(status_code=400, detail="Region column not found in data")
        
        stats = df.groupby('region').agg({
            'tower_id': 'count',
            'height_meters': 'mean' if 'height_meters' in df.columns else 'count',
            'signal_strength': 'mean' if 'signal_strength' in df.columns else 'count',
            'uptime_percent': 'mean' if 'uptime_percent' in df.columns else 'count',
        }).to_dict('index')
        
        # Convert to list format
        result = []
        for region, data in stats.items():
            result.append({
                "region": region,
                "tower_count": int(data.get('tower_id', 0)),
                "average_height": float(data.get('height_meters', 0)) if isinstance(data.get('height_meters'), (int, float)) else None,
                "average_signal_strength": float(data.get('signal_strength', 0)) if isinstance(data.get('signal_strength'), (int, float)) else None,
                "average_uptime": float(data.get('uptime_percent', 0)) if isinstance(data.get('uptime_percent'), (int, float)) else None,
            })
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating region stats: {str(e)}")


@router.get("/stats/by-state")
async def get_stats_by_state():
    """Get statistics grouped by state"""
    try:
        df = load_latest_tower_data()
        
        if 'state_code' not in df.columns:
            raise HTTPException(status_code=400, detail="State code column not found in data")
        
        stats = df.groupby('state_code').agg({
            'tower_id': 'count',
            'height_meters': 'mean' if 'height_meters' in df.columns else 'count',
            'signal_strength': 'mean' if 'signal_strength' in df.columns else 'count',
            'uptime_percent': 'mean' if 'uptime_percent' in df.columns else 'count',
        }).to_dict('index')
        
        # Convert to list format
        result = []
        for state, data in stats.items():
            result.append({
                "state_code": state,
                "state_name": df[df['state_code'] == state]['state_name'].iloc[0] if 'state_name' in df.columns else None,
                "tower_count": int(data.get('tower_id', 0)),
                "average_height": float(data.get('height_meters', 0)) if isinstance(data.get('height_meters'), (int, float)) else None,
                "average_signal_strength": float(data.get('signal_strength', 0)) if isinstance(data.get('signal_strength'), (int, float)) else None,
                "average_uptime": float(data.get('uptime_percent', 0)) if isinstance(data.get('uptime_percent'), (int, float)) else None,
            })
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating state stats: {str(e)}")

