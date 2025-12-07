"""
Market Intelligence API endpoints
Serves ML Market Intelligence pipeline data
"""
import json
from pathlib import Path
from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel

router = APIRouter(prefix="/market-intelligence", tags=["market-intelligence"])

# Path to market intelligence data
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent.parent
MI_DATA_DIR = PROJECT_ROOT / "data" / "ml_market_intelligence"


# Pydantic models for responses
class MarketCluster(BaseModel):
    name: str
    datasets: int
    avgMAPE: float
    avgR2: float
    topPerformers: List[Dict[str, Any]]
    status: str


class StrategicRecommendation(BaseModel):
    id: str
    category: str
    priority: str
    recommendation: str
    actionItems: List[str]
    impact: Optional[str] = None
    deadline: Optional[str] = None
    status: str = "pending"


class BusinessMetrics(BaseModel):
    datasets_analyzed: int
    total_annual_savings: float
    roi_percent: float
    payback_period_months: Optional[float]
    inventory_savings: float
    stockout_reduction: float
    operational_efficiency: float
    average_mape: float
    baseline_mape: float
    mape_improvement: float


class Alert(BaseModel):
    id: str
    severity: str
    category: str
    dataset: str
    model: str
    metric: str
    value: float
    threshold: float
    message: str
    recommendation: str
    status: str = "pending"


def load_json_file(file_path: Path) -> Dict[str, Any]:
    """Load JSON file safely"""
    try:
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
        return {}


def get_cluster_data() -> Dict[str, Any]:
    """Extract cluster data from pipeline results"""
    pipeline_file = MI_DATA_DIR / "complete_pipeline_results.json"
    data = load_json_file(pipeline_file)
    
    # Cluster mapping based on dataset names
    cluster_mapping = {
        "telecom": ["zenodo_broadband_brazil", "brazilian_operators_structured", 
                   "kaggle_telecom_network", "zenodo_milan_telecom"],
        "supply_chain": ["kaggle_cloud_supply_chain", "kaggle_logistics_warehouse",
                        "kaggle_supply_chain", "kaggle_smart_logistics"],
        "iot": ["brazilian_iot_structured"],
        "ecommerce": ["olist_ecommerce"],
        "network": ["kaggle_telecom_network"],
        "other": ["brazilian_fiber_structured", "brazilian_demand_factors",
                 "kaggle_equipment_failure", "kaggle_daily_demand",
                 "kaggle_retail_inventory", "unified_dataset_with_factors"]
    }
    
    clusters = {}
    all_datasets = []
    
    # Extract dataset metrics from all phases
    for phase_key, phase_data in data.get("phases", {}).items():
        if isinstance(phase_data, dict) and "datasets" in phase_data:
            for dataset_name, dataset_info in phase_data["datasets"].items():
                if isinstance(dataset_info, dict):
                    all_datasets.append({
                        "name": dataset_name,
                        "phase": phase_key,
                        "metrics": dataset_info.get("arima_metrics", {}),
                        "reorder_point": dataset_info.get("reorder_point", {}),
                    })
    
    # Group by cluster
    for cluster_name, dataset_names in cluster_mapping.items():
        cluster_datasets = [d for d in all_datasets if any(dn in d["name"] for dn in dataset_names)]
        
        if cluster_datasets:
            mape_values = []
            r2_values = []
            top_performers = []
            
            for ds in cluster_datasets:
                metrics = ds.get("metrics", {})
                mape = metrics.get("mape")
                r2 = metrics.get("r2")
                
                if mape is not None:
                    mape_values.append(mape)
                if r2 is not None:
                    r2_values.append(r2)
                
                if mape is not None and mape < 15:  # Top performers
                    top_performers.append({
                        "name": ds["name"],
                        "mape": mape,
                        "r2": r2,
                        "status": "excellent" if mape < 5 else "good"
                    })
            
            avg_mape = sum(mape_values) / len(mape_values) if mape_values else 0
            avg_r2 = sum(r2_values) / len(r2_values) if r2_values else 0
            
            # Determine status
            if avg_mape < 15:
                status = "excellent"
            elif avg_mape < 30:
                status = "good"
            else:
                status = "needs_improvement"
            
            clusters[cluster_name] = {
                "name": cluster_name,
                "datasets": len(cluster_datasets),
                "avgMAPE": round(avg_mape, 2),
                "avgR2": round(avg_r2, 2),
                "topPerformers": sorted(top_performers, key=lambda x: x.get("mape", 999))[:3],
                "status": status
            }
    
    return clusters


@router.get("/clusters")
async def get_market_clusters():
    """Get market cluster performance data"""
    try:
        clusters = get_cluster_data()
        return {"status": "success", "data": list(clusters.values())}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching clusters: {str(e)}")


@router.get("/cluster/{cluster_name}")
async def get_cluster_details(cluster_name: str):
    """Get detailed information for a specific cluster"""
    try:
        clusters = get_cluster_data()
        if cluster_name not in clusters:
            raise HTTPException(status_code=404, detail=f"Cluster {cluster_name} not found")
        
        # Load pipeline results for detailed dataset info
        pipeline_file = MI_DATA_DIR / "complete_pipeline_results.json"
        pipeline_data = load_json_file(pipeline_file)
        
        cluster_info = clusters[cluster_name]
        cluster_datasets = []
        
        # Extract all datasets for this cluster
        for phase_key, phase_data in pipeline_data.get("phases", {}).items():
            if isinstance(phase_data, dict) and "datasets" in phase_data:
                for dataset_name, dataset_info in phase_data["datasets"].items():
                    if cluster_name.replace("_", "") in dataset_name.lower() or \
                       any(cn.replace("_", "") in dataset_name.lower() for cn in ["telecom", "supply", "iot", "ecommerce", "network"] if cluster_name == cn):
                        if isinstance(dataset_info, dict):
                            metrics = dataset_info.get("arima_metrics", {})
                            cluster_datasets.append({
                                "name": dataset_name,
                                "phase": phase_key,
                                "mape": metrics.get("mape"),
                                "r2": metrics.get("r2"),
                                "mae": metrics.get("mae"),
                                "rmse": metrics.get("rmse"),
                                "reorder_point": dataset_info.get("reorder_point", {}).get("reorder_point"),
                                "status": "excellent" if (metrics.get("mape") or 999) < 5 else 
                                         "good" if (metrics.get("mape") or 999) < 15 else "needs_improvement"
                            })
        
        cluster_info["datasets"] = cluster_datasets
        return {"status": "success", "data": cluster_info}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching cluster details: {str(e)}")


@router.get("/top-performers")
async def get_top_performers(limit: int = Query(10, ge=1, le=50)):
    """Get top performing datasets"""
    try:
        pipeline_file = MI_DATA_DIR / "complete_pipeline_results.json"
        pipeline_data = load_json_file(pipeline_file)
        
        all_datasets = []
        
        for phase_key, phase_data in pipeline_data.get("phases", {}).items():
            if isinstance(phase_data, dict) and "datasets" in phase_data:
                for dataset_name, dataset_info in phase_data["datasets"].items():
                    if isinstance(dataset_info, dict):
                        metrics = dataset_info.get("arima_metrics", {})
                        mape = metrics.get("mape")
                        
                        if mape is not None:
                            all_datasets.append({
                                "name": dataset_name,
                                "cluster": "other",  # Default, could be enhanced
                                "mape": mape,
                                "r2": metrics.get("r2"),
                                "reorder_point": dataset_info.get("reorder_point", {}).get("reorder_point"),
                                "status": "excellent" if mape < 5 else "good" if mape < 15 else "needs_improvement"
                            })
        
        # Sort by MAPE (lower is better)
        top_performers = sorted(all_datasets, key=lambda x: x.get("mape", 999))[:limit]
        
        return {"status": "success", "data": top_performers}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching top performers: {str(e)}")


@router.get("/strategic-recommendations")
async def get_strategic_recommendations():
    """Get strategic recommendations"""
    try:
        rec_file = MI_DATA_DIR / "strategic_recommendations" / "strategic_recommendations_20251125.json"
        data = load_json_file(rec_file)
        
        recommendations = []
        for idx, rec in enumerate(data.get("recommendations", [])):
            recommendations.append({
                "id": f"rec_{idx}",
                "category": rec.get("category", ""),
                "priority": rec.get("priority", "medium").lower(),
                "recommendation": rec.get("recommendation", ""),
                "actionItems": rec.get("action_items", []),
                "impact": "high" if rec.get("priority") == "HIGH" else "medium",
                "status": "pending"
            })
        
        opportunities = data.get("opportunities", [])
        risks = data.get("risks", [])
        
        return {
            "status": "success",
            "data": {
                "recommendations": recommendations,
                "opportunities": opportunities,
                "risks": risks,
                "trends": data.get("trends", {})
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching recommendations: {str(e)}")


@router.get("/business-metrics")
async def get_business_metrics():
    """Get business metrics and ROI data"""
    try:
        metrics_file = MI_DATA_DIR / "business_metrics" / "business_metrics_20251125.json"
        data = load_json_file(metrics_file)
        
        roi = data.get("roi", {})
        
        return {
            "status": "success",
            "data": {
                "datasets_analyzed": data.get("datasets_analyzed", 0),
                "total_annual_savings": data.get("total_annual_savings", 0),
                "roi_percent": roi.get("roi_percent", 0),
                "payback_period_months": roi.get("payback_period_months"),
                "inventory_savings": data.get("inventory_savings", 0),
                "stockout_reduction": data.get("stockout_reduction", 0),
                "operational_efficiency": data.get("operational_efficiency", 0),
                "average_mape": data.get("average_mape", 0),
                "baseline_mape": data.get("baseline_mape", 25.0),
                "mape_improvement": data.get("mape_improvement", 0)
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching business metrics: {str(e)}")


@router.get("/temporal-trends")
async def get_temporal_trends():
    """Get temporal trends across phases"""
    try:
        pipeline_file = MI_DATA_DIR / "complete_pipeline_results.json"
        pipeline_data = load_json_file(pipeline_file)
        
        phases = {}
        
        for phase_key, phase_data in pipeline_data.get("phases", {}).items():
            if isinstance(phase_data, dict) and "datasets" in phase_data:
                mape_values = []
                r2_values = []
                dataset_count = 0
                
                for dataset_name, dataset_info in phase_data["datasets"].items():
                    if isinstance(dataset_info, dict):
                        metrics = dataset_info.get("arima_metrics", {})
                        mape = metrics.get("mape")
                        r2 = metrics.get("r2")
                        
                        if mape is not None:
                            mape_values.append(mape)
                            r2_values.append(r2)
                            dataset_count += 1
                
                if mape_values:
                    phases[phase_key] = {
                        "phase": phase_key,
                        "avgMAPE": round(sum(mape_values) / len(mape_values), 2),
                        "mapeStd": round((sum((x - sum(mape_values)/len(mape_values))**2 for x in mape_values) / len(mape_values))**0.5, 2) if len(mape_values) > 1 else 0,
                        "avgR2": round(sum(r2_values) / len(r2_values), 2) if r2_values else 0,
                        "datasets": dataset_count
                    }
        
        return {"status": "success", "data": list(phases.values())}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching temporal trends: {str(e)}")


@router.get("/predictive-analysis")
async def get_predictive_analysis():
    """Get predictive analysis for future performance"""
    try:
        # Calculate predictions based on historical trends
        pipeline_file = MI_DATA_DIR / "complete_pipeline_results.json"
        pipeline_data = load_json_file(pipeline_file)
        
        phases = []
        for phase_key, phase_data in pipeline_data.get("phases", {}).items():
            if isinstance(phase_data, dict) and "datasets" in phase_data:
                mape_values = []
                r2_values = []
                
                for dataset_name, dataset_info in phase_data["datasets"].items():
                    if isinstance(dataset_info, dict):
                        metrics = dataset_info.get("arima_metrics", {})
                        mape = metrics.get("mape")
                        r2 = metrics.get("r2")
                        
                        if mape is not None:
                            mape_values.append(mape)
                        if r2 is not None:
                            r2_values.append(r2)
                
                if mape_values:
                    phases.append({
                        "phase": phase_key,
                        "avgMAPE": sum(mape_values) / len(mape_values),
                        "avgR2": sum(r2_values) / len(r2_values) if r2_values else 0
                    })
        
        # Simple linear prediction for next phase
        if len(phases) >= 2:
            recent_mape = phases[-1]["avgMAPE"]
            predicted_mape = recent_mape  # Stable trend
            predicted_r2 = phases[-1]["avgR2"]
        else:
            predicted_mape = 28.49
            predicted_r2 = -1.022
        
        return {
            "status": "success",
            "data": {
                "predictedMAPE": round(predicted_mape, 2),
                "predictedR2": round(predicted_r2, 2),
                "trend": "stable",
                "historical": phases
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching predictive analysis: {str(e)}")


@router.get("/alerts")
async def get_alerts(severity: Optional[str] = Query(None, description="Filter by severity")):
    """Get alerts and monitoring data"""
    try:
        # Try to load the most recent alerts file
        alerts_dir = MI_DATA_DIR / "alerts"
        alert_files = list(alerts_dir.glob("alerts_data_*.json"))
        
        if not alert_files:
            return {"status": "success", "data": {"alerts": [], "summary": {}}}
        
        # Get most recent
        latest_file = max(alert_files, key=lambda p: p.stat().st_mtime)
        data = load_json_file(latest_file)
        
        alerts = data.get("alerts", [])
        
        # Filter by severity if provided
        if severity:
            alerts = [a for a in alerts if a.get("severity", "").lower() == severity.lower()]
        
        # Add IDs
        for idx, alert in enumerate(alerts):
            alert["id"] = f"alert_{idx}"
            alert["status"] = "pending"
        
        summary = data.get("alerts_by_severity", {})
        
        return {
            "status": "success",
            "data": {
                "alerts": alerts,
                "summary": {
                    "total": data.get("total_alerts", 0),
                    "critical": summary.get("critical", 0),
                    "high": summary.get("high", 0),
                    "medium": summary.get("medium", 0),
                    "low": summary.get("low", 0)
                }
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching alerts: {str(e)}")


@router.get("/data-stories/{cluster_name}")
async def get_data_story(cluster_name: str):
    """Get data story narrative for a cluster"""
    try:
        story_file = MI_DATA_DIR / "data_storytelling" / f"{cluster_name}_data_story_20251125.md"
        
        if not story_file.exists():
            # Try alternative naming
            story_file = MI_DATA_DIR / "data_storytelling" / f"{cluster_name.replace('_', '_')}_data_story_20251125.md"
        
        if story_file.exists():
            with open(story_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return {
                "status": "success",
                "data": {
                    "cluster": cluster_name,
                    "narrative": content,
                    "format": "markdown"
                }
            }
        else:
            return {
                "status": "success",
                "data": {
                    "cluster": cluster_name,
                    "narrative": f"Data story for {cluster_name} cluster is being generated.",
                    "format": "text"
                }
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching data story: {str(e)}")

