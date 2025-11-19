# FastAPI Endpoint Template for Temporal Features Summary
# Copy this to: backend/app/api/v1/routes/temporal_features.py
# Add to existing router

from fastapi import APIRouter, Query, Depends, HTTPException
from typing import Optional, List, Dict
from datetime import date, datetime, timedelta
from sqlalchemy import text
import math
import json

from backend.services.database_service import db_service
from backend.app.api.v1.schemas.features import FeatureCategoryResponse, CalendarFeatures
from backend.app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/features/temporal", tags=["temporal"])

# ============================================================================
# NEW ENDPOINT: Temporal Summary (All-in-One)
# ============================================================================

@router.get("/summary")
async def get_temporal_summary(
    item_id: Optional[int] = Query(None, description="Filter by item ID"),
    site_id: Optional[int] = Query(None, description="Filter by site ID"),
    start_date: Optional[date] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="End date (YYYY-MM-DD)")
):
    """
    Get comprehensive temporal features summary.
    
    Returns:
        - events: Brazilian calendar events
        - seasonality_matrix: 12x7 matrix (months × weekdays)
        - cyclical_samples: Sin/cos encoding samples
        - forecast_slices: Actual vs predicted demand
        - summary: Summary statistics
    """
    try:
        # Set default date range
        if not start_date:
            start_date = date.today() - timedelta(days=30)
        if not end_date:
            end_date = date.today() + timedelta(days=30)
        
        # 1. Get Brazilian calendar events
        events = await _get_brazilian_calendar_events(start_date, end_date)
        
        # 2. Get temporal features analysis
        temporal_analysis = await _get_temporal_analysis(item_id, site_id, start_date, end_date)
        
        # 3. Build seasonality matrix
        seasonality_matrix = _build_seasonality_matrix(temporal_analysis)
        
        # 4. Get cyclical encoding samples
        cyclical_samples = _get_cyclical_samples(temporal_analysis)
        
        # 5. Get forecast slices (if available)
        forecast_slices = await _get_forecast_slices(item_id, site_id, start_date, end_date)
        
        # 6. Build summary
        summary = _build_temporal_summary(events, temporal_analysis)
        
        return {
            'events': events,
            'seasonality_matrix': seasonality_matrix,
            'cyclical_samples': cyclical_samples,
            'forecast_slices': forecast_slices,
            'summary': summary,
            'metadata': {
                'item_id': item_id,
                'site_id': site_id,
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat(),
                'generated_at': datetime.utcnow().isoformat(),
                'data_source': 'database' if temporal_analysis else 'mock'
            }
        }
    
    except Exception as e:
        logger.error(f"Error getting temporal summary: {e}", exc_info=True)
        # Fallback to mock data
        return _generate_mock_temporal_summary(start_date, end_date)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

async def _get_brazilian_calendar_events(start_date: date, end_date: date) -> List[Dict]:
    """Get Brazilian calendar events for date range."""
    try:
        with db_service.get_session() as session:
            result = session.execute(
                text("""
                SELECT 
                    full_date,
                    is_feriado,
                    is_carnaval,
                    is_natal,
                    is_verao,
                    is_chuva_sazonal,
                    nome_feriado,
                    event_name,
                    descricao,
                    impact_demanda,
                    demand_delta_percent,
                    narrative,
                    recommended_actions
                FROM analytics.dim_brazilian_calendar
                WHERE full_date >= :start_date
                  AND full_date <= :end_date
                  AND (is_feriado = true OR is_carnaval = true OR is_chuva_sazonal = true)
                ORDER BY full_date
                """),
                {'start_date': start_date, 'end_date': end_date}
            )
            rows = result.fetchall()
        
        events = []
        for row in rows:
            events.append({
                'id': f"event_{row.full_date.isoformat()}",
                'date': row.full_date.isoformat(),
                'label': row.event_name or row.nome_feriado or 'Evento',
                'impactScore': float(row.impact_demanda - 1.0) if row.impact_demanda else 0.0,
                'demandDelta': float(row.demand_delta_percent) if row.demand_delta_percent else 0.0,
                'narrative': row.narrative or row.descricao or '',
                'recommendedActions': row.recommended_actions or [],
                'type': 'carnaval' if row.is_carnaval else 'feriado' if row.is_feriado else 'seasonal'
            })
        
        return events
    
    except Exception as e:
        logger.warning(f"Error fetching calendar events, using mock: {e}")
        return _generate_mock_events(start_date, end_date)


async def _get_temporal_analysis(
    item_id: Optional[int],
    site_id: Optional[int],
    start_date: date,
    end_date: date
) -> Optional[Dict]:
    """Get temporal features analysis."""
    try:
        query = """
        SELECT *
        FROM analytics.temporal_features_analysis
        WHERE analysis_date >= :start_date
          AND analysis_date <= :end_date
        """
        params = {'start_date': start_date, 'end_date': end_date}
        
        if item_id:
            query += " AND item_id = :item_id"
            params['item_id'] = item_id
        
        if site_id:
            query += " AND site_id = :site_id"
            params['site_id'] = site_id
        
        query += " ORDER BY analysis_date DESC LIMIT 1"
        
        with db_service.get_session() as session:
            result = session.execute(text(query), params)
            row = result.fetchone()
        
        if not row:
            return None
        
        return {
            'seasonality_factor_monthly': row.seasonality_factor_monthly if isinstance(row.seasonality_factor_monthly, dict) else json.loads(row.seasonality_factor_monthly) if row.seasonality_factor_monthly else {},
            'seasonality_factor_weekly': row.seasonality_factor_weekly if isinstance(row.seasonality_factor_weekly, dict) else json.loads(row.seasonality_factor_weekly) if row.seasonality_factor_weekly else {},
            'seasonality_strength': float(row.seasonality_strength) if row.seasonality_strength else 0.0,
            'weekday_avg_demand': row.weekday_avg_demand if isinstance(row.weekday_avg_demand, dict) else json.loads(row.weekday_avg_demand) if row.weekday_avg_demand else {},
            'weekday_volatility': row.weekday_volatility if isinstance(row.weekday_volatility, dict) else json.loads(row.weekday_volatility) if row.weekday_volatility else {},
            'weekend_boost_factor': float(row.weekend_boost_factor) if row.weekend_boost_factor else 1.0
        }
    
    except Exception as e:
        logger.warning(f"Error fetching temporal analysis, using defaults: {e}")
        return None


def _build_seasonality_matrix(temporal_analysis: Optional[Dict]) -> List[List[float]]:
    """Build 12x7 seasonality matrix (months × weekdays)."""
    matrix = []
    
    if not temporal_analysis:
        # Default: all 1.0
        return [[1.0] * 7 for _ in range(12)]
    
    monthly = temporal_analysis.get('seasonality_factor_monthly', {})
    weekly = temporal_analysis.get('seasonality_factor_weekly', {})
    
    for month in range(1, 13):
        month_factor = monthly.get(month, 1.0) if isinstance(monthly, dict) else 1.0
        row = []
        for weekday in range(7):
            weekday_factor = weekly.get(weekday, 1.0) if isinstance(weekly, dict) else 1.0
            row.append(float(month_factor * weekday_factor))
        matrix.append(row)
    
    return matrix


def _get_cyclical_samples(temporal_analysis: Optional[Dict]) -> List[Dict]:
    """Get cyclical encoding samples (24 hours)."""
    samples = []
    
    for hour in range(24):
        # Calculate sin/cos for hour of day
        sin_val = math.sin(2 * math.pi * hour / 24)
        cos_val = math.cos(2 * math.pi * hour / 24)
        
        samples.append({
            'label': f"{hour:02d}:00",
            'value': hour,
            'sin': float(sin_val),
            'cos': float(cos_val)
        })
    
    return samples


async def _get_forecast_slices(
    item_id: Optional[int],
    site_id: Optional[int],
    start_date: date,
    end_date: date
) -> List[Dict]:
    """Get forecast slices for comparison."""
    try:
        query = """
        SELECT 
            f.full_date,
            f.yhat as predicted,
            d.quantity as actual
        FROM analytics.forecasts f
        LEFT JOIN core.fact_demand_daily d 
            ON f.item_id = d.item_id 
            AND f.site_id = d.site_id 
            AND f.full_date = d.full_date
        WHERE f.full_date >= :start_date
          AND f.full_date <= :end_date
          AND f.horizon_days = 7
        """
        params = {'start_date': start_date, 'end_date': end_date}
        
        if item_id:
            query += " AND f.item_id = :item_id"
            params['item_id'] = item_id
        
        if site_id:
            query += " AND f.site_id = :site_id"
            params['site_id'] = site_id
        
        query += " ORDER BY f.full_date LIMIT 30"
        
        with db_service.get_session() as session:
            result = session.execute(text(query), params)
            rows = result.fetchall()
        
        slices = []
        for row in rows:
            slices.append({
                'date': row.full_date.isoformat(),
                'actual': float(row.actual) if row.actual else None,
                'predicted': float(row.predicted) if row.predicted else None
            })
        
        return slices
    
    except Exception as e:
        logger.warning(f"Error fetching forecast slices: {e}")
        return []


def _build_temporal_summary(events: List[Dict], temporal_analysis: Optional[Dict]) -> Dict:
    """Build summary statistics."""
    # Find next event
    today = date.today()
    next_event = None
    for event in events:
        event_date = date.fromisoformat(event['date'])
        if event_date >= today:
            next_event = event
            break
    
    # Calculate confidence (based on seasonality strength)
    confidence = 0.85
    if temporal_analysis:
        seasonality_strength = temporal_analysis.get('seasonality_strength', 0.0)
        confidence = 0.7 + (seasonality_strength * 0.3)  # 0.7 to 1.0
    
    # Determine risk level
    risk_level = 'low'
    if next_event:
        impact = abs(next_event.get('impactScore', 0))
        if impact > 0.3:
            risk_level = 'high'
        elif impact > 0.15:
            risk_level = 'medium'
    
    return {
        'nextEvent': next_event,
        'confidence': float(confidence),
        'riskLevel': risk_level,
        'totalEvents': len(events),
        'highImpactEvents': len([e for e in events if abs(e.get('impactScore', 0)) > 0.2])
    }


# ============================================================================
# MOCK DATA GENERATORS (Fallback)
# ============================================================================

def _generate_mock_events(start_date: date, end_date: date) -> List[Dict]:
    """Generate mock events for fallback."""
    events = []
    
    # Carnaval (approximate dates)
    carnaval_2025 = date(2025, 2, 25)
    if start_date <= carnaval_2025 <= end_date:
        events.append({
            'id': 'event_carnaval_2025',
            'date': carnaval_2025.isoformat(),
            'label': 'Carnaval 2025',
            'impactScore': -0.3,
            'demandDelta': -30.0,
            'narrative': 'Carnaval reduz atividades em 30%, mas demanda aumenta 50% antes/depois',
            'recommendedActions': [
                'Aumentar estoque 30% antes do Carnaval',
                'Planejar manutenções preventivas pós-Carnaval'
            ],
            'type': 'carnaval'
        })
    
    # Estação Chuvosa
    chuva_start = date(2025, 5, 1)
    if start_date <= chuva_start <= end_date:
        events.append({
            'id': 'event_chuva_2025',
            'date': chuva_start.isoformat(),
            'label': 'Estação Chuvosa',
            'impactScore': 0.4,
            'demandDelta': 40.0,
            'narrative': 'Chuva sazonal aumenta demanda por materiais anti-corrosão em 40%',
            'recommendedActions': [
                'Aumentar estoque de materiais anti-corrosão',
                'Acelerar manutenções preventivas antes da chuva'
            ],
            'type': 'seasonal'
        })
    
    return events


def _generate_mock_temporal_summary(start_date: date, end_date: date) -> Dict:
    """Generate complete mock temporal summary."""
    events = _generate_mock_events(start_date, end_date)
    
    # Mock seasonality matrix
    seasonality_matrix = [[1.0] * 7 for _ in range(12)]
    
    # Mock cyclical samples
    cyclical_samples = []
    for hour in range(24):
        cyclical_samples.append({
            'label': f"{hour:02d}:00",
            'value': hour,
            'sin': math.sin(2 * math.pi * hour / 24),
            'cos': math.cos(2 * math.pi * hour / 24)
        })
    
    # Mock forecast slices
    forecast_slices = []
    current = start_date
    while current <= end_date and len(forecast_slices) < 30:
        forecast_slices.append({
            'date': current.isoformat(),
            'actual': 100 + (len(forecast_slices) % 20),
            'predicted': 105 + (len(forecast_slices) % 20)
        })
        current += timedelta(days=1)
    
    # Mock summary
    summary = {
        'nextEvent': events[0] if events else None,
        'confidence': 0.85,
        'riskLevel': 'medium',
        'totalEvents': len(events),
        'highImpactEvents': len([e for e in events if abs(e.get('impactScore', 0)) > 0.2])
    }
    
    return {
        'events': events,
        'seasonality_matrix': seasonality_matrix,
        'cyclical_samples': cyclical_samples,
        'forecast_slices': forecast_slices,
        'summary': summary,
        'metadata': {
            'item_id': None,
            'site_id': None,
            'start_date': start_date.isoformat(),
            'end_date': end_date.isoformat(),
            'generated_at': datetime.utcnow().isoformat(),
            'data_source': 'mock'
        }
    }

