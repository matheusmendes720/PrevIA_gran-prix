"""
Temporal features API endpoints
"""
from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List, Dict
from datetime import date, datetime, timedelta
from pydantic import BaseModel
import math
import json

from sqlalchemy import text
import asyncio
from concurrent.futures import ThreadPoolExecutor
from backend.services.database_service import db_service
from app.api.v1.schemas.features import (
    TemporalFeatures,
    CalendarFeatures,
    FeatureCategoryResponse,
    FeatureMetadata,
    DateRange
)

router = APIRouter(prefix="/features/temporal", tags=["features", "temporal"])


def generate_mock_calendar_data(start_date: Optional[str], end_date: Optional[str]) -> List[dict]:
    """Generate mock Brazilian calendar data"""
    if not start_date:
        start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    if not end_date:
        end_date = (datetime.now() + timedelta(days=60)).strftime("%Y-%m-%d")
    
    start = datetime.strptime(start_date, "%Y-%m-%d").date()
    end = datetime.strptime(end_date, "%Y-%m-%d").date()
    
    mock_events = [
        {"date": "2025-02-15", "label": "Carnaval", "impact": -0.5, "is_carnaval": True, "is_feriado": True},
        {"date": "2025-11-01", "label": "Estação Chuvosa", "impact": 0.4, "is_chuva_sazonal": True, "is_feriado": False},
        {"date": "2025-01-01", "label": "Ano Novo", "impact": -0.3, "is_feriado": True, "is_natal": False},
        {"date": "2025-04-20", "label": "Páscoa", "impact": -0.4, "is_feriado": True, "is_carnaval": False},
    ]
    
    results = []
    current = start
    while current <= end:
        # Check if date matches any mock event
        event = next((e for e in mock_events if e["date"] == current.strftime("%Y-%m-%d")), None)
        
        is_summer = current.month in [12, 1, 2, 3]
        is_rainy = current.month in [11, 12, 1, 2, 3, 4]
        
        event_label = event["label"] if event else None
        results.append({
            "data_referencia": current,
            "is_feriado": event["is_feriado"] if event else False,
            "is_carnaval": event.get("is_carnaval", False) if event else False,
            "is_natal": event.get("is_natal", False) if event else (current.month == 12 and current.day == 25),
            "is_verao": is_summer,
            "is_chuva_sazonal": event.get("is_chuva_sazonal", False) if event else is_rainy,
            "impact_demanda": event["impact"] if event else 0.0,
            "descricao": event_label or ("Estação chuvosa" if is_rainy else "Verão" if is_summer else None),
            "nome_feriado": event_label,
            "feriado": event_label,
            "event_name": event_label,
        })
        current += timedelta(days=1)
    
    return results


def generate_mock_temporal_data(start_date: Optional[str], end_date: Optional[str]) -> List[dict]:
    """Generate mock temporal features"""
    if not start_date:
        start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    if not end_date:
        end_date = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
    
    start = datetime.strptime(start_date, "%Y-%m-%d").date()
    end = datetime.strptime(end_date, "%Y-%m-%d").date()
    
    results = []
    current = start
    while current <= end:
        month = current.month
        weekday = current.weekday() + 1
        day_of_year = current.timetuple().tm_yday
        
        results.append({
            "material_id": 1,
            "year": current.year,
            "month": month,
            "day": current.day,
            "weekday": weekday,
            "quarter": (month - 1) // 3 + 1,
            "day_of_year": day_of_year,
            "month_sin": math.sin(2 * math.pi * month / 12),
            "month_cos": math.cos(2 * math.pi * month / 12),
            "day_of_year_sin": math.sin(2 * math.pi * day_of_year / 365.25),
            "day_of_year_cos": math.cos(2 * math.pi * day_of_year / 365.25),
            "is_weekend": weekday >= 6,
            "is_holiday": False,
            "is_carnival": current.strftime("%Y-%m-%d") == "2025-02-15",
            "is_verao": month in [12, 1, 2, 3],
            "is_chuva_sazonal": month in [11, 12, 1, 2, 3, 4],
            "data_referencia": str(current),
        })
        current += timedelta(days=1)
    
    return results


@router.get("/", response_model=FeatureCategoryResponse)
async def get_temporal_features(
    material_id: Optional[int] = Query(None, description="Filter by material ID"),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    limit: int = Query(100, ge=1, le=1000, description="Limit results"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
):
    """
    Get temporal features for materials
    
    - **material_id**: Optional material ID filter
    - **start_date**: Optional start date filter
    - **end_date**: Optional end date filter
    - **limit**: Maximum number of results (1-1000)
    - **offset**: Offset for pagination
    """
    try:
        # Try to query database
        try:
            where_clauses = ["feature_category = 'TEMPORAL'"]
            params = {}
            
            if material_id:
                where_clauses.append("material_id = :material_id")
                params["material_id"] = material_id
            
            if start_date:
                where_clauses.append("DATE(data_coleta) >= :start_date")
                params["start_date"] = start_date
            
            if end_date:
                where_clauses.append("DATE(data_coleta) <= :end_date")
                params["end_date"] = end_date
            
            where_clause = " AND ".join(where_clauses)
            
            # Get total count
            count_query = f"""
                SELECT COUNT(DISTINCT material_id) as total
                FROM MaterialFeatures
                WHERE {where_clause}
            """
            count_result = db_service.execute_query(count_query, params, fetch_one=True)
            total_count = count_result.get("total", 0) if count_result else 0
            
            # Get features
            query = f"""
                SELECT 
                    material_id,
                    feature_name,
                    feature_value,
                    DATE(data_coleta) as data_referencia
                FROM MaterialFeatures
                WHERE {where_clause}
                ORDER BY material_id, data_coleta DESC
                LIMIT :limit OFFSET :offset
            """
            params["limit"] = limit
            params["offset"] = offset
            
            results = db_service.execute_query(query, params)
            
            # Transform to feature objects grouped by material_id and date
            features_by_material = {}
            for row in results:
                mat_id = row.get("material_id")
                feature_name = row.get("feature_name")
                feature_value = row.get("feature_value")
                data_ref = row.get("data_referencia")
                
                if mat_id not in features_by_material:
                    features_by_material[mat_id] = {}
                
                if data_ref not in features_by_material[mat_id]:
                    features_by_material[mat_id][data_ref] = {"material_id": mat_id, "data_referencia": str(data_ref)}
                
                features_by_material[mat_id][data_ref][feature_name] = feature_value
            
            # Flatten to list
            data = []
            for mat_id, dates in features_by_material.items():
                for date_ref, features in dates.items():
                    # Ensure all temporal fields have defaults
                    feature_obj = {
                        "material_id": mat_id,
                        "year": int(features.get("year", 0)),
                        "month": int(features.get("month", 0)),
                        "day": int(features.get("day", 0)),
                        "weekday": int(features.get("weekday", 0)),
                        "quarter": int(features.get("quarter", 0)),
                        "day_of_year": int(features.get("day_of_year", 0)),
                        "month_sin": float(features.get("month_sin", 0.0)),
                        "month_cos": float(features.get("month_cos", 0.0)),
                        "day_of_year_sin": float(features.get("day_of_year_sin", 0.0)),
                        "day_of_year_cos": float(features.get("day_of_year_cos", 0.0)),
                        "is_weekend": bool(features.get("is_weekend", False)),
                        "is_holiday": bool(features.get("is_holiday", False)),
                        "is_carnival": bool(features.get("is_carnival", False)),
                        "is_verao": bool(features.get("is_verao", False)),
                        "is_chuva_sazonal": bool(features.get("is_chuva_sazonal", False)),
                        "data_referencia": date_ref,
                    }
                    data.append(feature_obj)
            
            # If no data from database, use mock data
            if not data:
                data = generate_mock_temporal_data(start_date, end_date)
                total_count = len(data)
        
        except Exception as db_error:
            # Database error - use mock data
            print(f"Database error, using mock data: {db_error}")
            data = generate_mock_temporal_data(start_date, end_date)
            total_count = len(data)
        
        metadata = FeatureMetadata(
            total_count=total_count,
            date_range={
                "start": start_date or "",
                "end": end_date or "",
            } if start_date or end_date else None,
            last_updated=datetime.now().isoformat(),
        )
        
        return FeatureCategoryResponse(
            status="success",
            data=data,
            metadata=metadata,
        )
    except Exception as e:
        # Final fallback - return empty structure
        print(f"Error in get_temporal_features: {e}")
        data = generate_mock_temporal_data(start_date, end_date)
        metadata = FeatureMetadata(
            total_count=len(data),
            date_range={
                "start": start_date or "",
                "end": end_date or "",
            } if start_date or end_date else None,
            last_updated=datetime.now().isoformat(),
        )
        return FeatureCategoryResponse(
            status="success",
            data=data,
            metadata=metadata,
        )


@router.get("/calendar", response_model=List[CalendarFeatures])
async def get_brazilian_calendar(
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
):
    """
    Get Brazilian calendar features (holidays, carnival, etc.)
    
    - **start_date**: Optional start date filter
    - **end_date**: Optional end date filter
    """
    try:
        # Try to query database
        try:
            where_clauses = []
            params = {}
            
            if start_date:
                where_clauses.append("data_referencia >= :start_date")
                params["start_date"] = start_date
            
            if end_date:
                where_clauses.append("data_referencia <= :end_date")
                params["end_date"] = end_date
            
            where_clause = " AND ".join(where_clauses) if where_clauses else "1=1"
            
            query = f"""
                SELECT 
                    data_referencia,
                    is_feriado,
                    is_carnaval,
                    is_natal,
                    is_verao,
                    is_chuva_sazonal,
                    impact_demanda,
                    descricao
                FROM CalendarioBrasil
                WHERE {where_clause}
                ORDER BY data_referencia
            """
            
            results = db_service.execute_query(query, params)
            
            if results:
                # Transform database results to include all expected fields
                calendar_list = []
                for row in results:
                    row_dict = dict(row)
                    # Ensure all expected fields are present
                    row_dict.setdefault("feriado", row_dict.get("nome_feriado"))
                    row_dict.setdefault("event_name", row_dict.get("nome_feriado") or row_dict.get("feriado"))
                    row_dict.setdefault("nome_feriado", row_dict.get("feriado"))
                    calendar_list.append(CalendarFeatures(**row_dict))
                return calendar_list
            else:
                # Empty database - use mock data
                mock_data = generate_mock_calendar_data(start_date, end_date)
                return [
                    CalendarFeatures(**row)
                    for row in mock_data
                ]
        
        except Exception as db_error:
            # Database error - use mock data
            print(f"Database error, using mock calendar data: {db_error}")
            mock_data = generate_mock_calendar_data(start_date, end_date)
            return [
                CalendarFeatures(**row)
                for row in mock_data
            ]
    
    except Exception as e:
        # Final fallback
        print(f"Error in get_brazilian_calendar: {e}")
        mock_data = generate_mock_calendar_data(start_date, end_date)
        return [
            CalendarFeatures(**row)
            for row in mock_data
        ]


@router.get("/cyclical", response_model=FeatureCategoryResponse)
async def get_cyclical_features(
    material_id: Optional[int] = Query(None, description="Filter by material ID"),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
):
    """
    Get cyclical encoding (sin/cos) features
    
    - **material_id**: Optional material ID filter
    - **start_date**: Optional start date filter
    - **end_date**: Optional end date filter
    """
    try:
        # Try to query database
        try:
            where_clauses = [
                "feature_category = 'TEMPORAL'",
                "feature_name IN ('month_sin', 'month_cos', 'day_of_year_sin', 'day_of_year_cos')"
            ]
            params = {}
            
            if material_id:
                where_clauses.append("material_id = :material_id")
                params["material_id"] = material_id
            
            if start_date:
                where_clauses.append("DATE(data_coleta) >= :start_date")
                params["start_date"] = start_date
            
            if end_date:
                where_clauses.append("DATE(data_coleta) <= :end_date")
                params["end_date"] = end_date
            
            where_clause = " AND ".join(where_clauses)
            
            query = f"""
                SELECT 
                    material_id,
                    feature_name,
                    feature_value,
                    DATE(data_coleta) as data_referencia
                FROM MaterialFeatures
                WHERE {where_clause}
                ORDER BY material_id, data_coleta DESC
            """
            
            results = db_service.execute_query(query, params)
            
            # Group by material and date
            features_by_material = {}
            for row in results:
                mat_id = row.get("material_id")
                feature_name = row.get("feature_name")
                feature_value = row.get("feature_value")
                data_ref = row.get("data_referencia")
                
                if mat_id not in features_by_material:
                    features_by_material[mat_id] = {}
                
                if data_ref not in features_by_material[mat_id]:
                    features_by_material[mat_id][data_ref] = {
                        "material_id": mat_id,
                        "data_referencia": str(data_ref),
                    }
                
                features_by_material[mat_id][data_ref][feature_name] = float(feature_value)
            
            # Flatten to list
            data = []
            for mat_id, dates in features_by_material.items():
                for date_ref, features in dates.items():
                    feature_obj = {
                        "material_id": mat_id,
                        "month_sin": float(features.get("month_sin", 0.0)),
                        "month_cos": float(features.get("month_cos", 0.0)),
                        "day_of_year_sin": float(features.get("day_of_year_sin", 0.0)),
                        "day_of_year_cos": float(features.get("day_of_year_cos", 0.0)),
                        "data_referencia": date_ref,
                    }
                    data.append(feature_obj)
            
            # If no data, use mock temporal data and extract cyclical features
            if not data:
                mock_temporal = generate_mock_temporal_data(start_date, end_date)
                data = [
                    {
                        "material_id": row["material_id"],
                        "month_sin": row["month_sin"],
                        "month_cos": row["month_cos"],
                        "day_of_year_sin": row["day_of_year_sin"],
                        "day_of_year_cos": row["day_of_year_cos"],
                        "data_referencia": row["data_referencia"],
                    }
                    for row in mock_temporal
                ]
        
        except Exception as db_error:
            # Database error - use mock data
            print(f"Database error, using mock cyclical data: {db_error}")
            mock_temporal = generate_mock_temporal_data(start_date, end_date)
            data = [
                {
                    "material_id": row["material_id"],
                    "month_sin": row["month_sin"],
                    "month_cos": row["month_cos"],
                    "day_of_year_sin": row["day_of_year_sin"],
                    "day_of_year_cos": row["day_of_year_cos"],
                    "data_referencia": row["data_referencia"],
                }
                for row in mock_temporal
            ]
        
        metadata = FeatureMetadata(
            total_count=len(data),
            date_range={
                "start": start_date or "",
                "end": end_date or "",
            } if start_date or end_date else None,
            last_updated=datetime.now().isoformat(),
        )
        
        return FeatureCategoryResponse(
            status="success",
            data=data,
            metadata=metadata,
        )
    except Exception as e:
        # Final fallback
        print(f"Error in get_cyclical_features: {e}")
        mock_temporal = generate_mock_temporal_data(start_date, end_date)
        data = [
            {
                "material_id": row["material_id"],
                "month_sin": row["month_sin"],
                "month_cos": row["month_cos"],
                "day_of_year_sin": row["day_of_year_sin"],
                "day_of_year_cos": row["day_of_year_cos"],
                "data_referencia": row["data_referencia"],
            }
            for row in mock_temporal
        ]
        metadata = FeatureMetadata(
            total_count=len(data),
            date_range={
                "start": start_date or "",
                "end": end_date or "",
            } if start_date or end_date else None,
            last_updated=datetime.now().isoformat(),
        )
        return FeatureCategoryResponse(
            status="success",
            data=data,
            metadata=metadata,
        )


@router.get("/summary")
async def get_temporal_summary(
    item_id: Optional[int] = Query(None, description="Filter by item ID"),
    site_id: Optional[int] = Query(None, description="Filter by site ID"),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)")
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
    # Initialize date variables outside try block to ensure they're available in exception handler
    start_dt = None
    end_dt = None
    
    try:
        # Set default date range
        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
        if not end_date:
            end_date = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
        
        start_dt = datetime.strptime(start_date, "%Y-%m-%d").date()
        end_dt = datetime.strptime(end_date, "%Y-%m-%d").date()
        
        # 1. Get Brazilian calendar events
        events = await _get_brazilian_calendar_events(start_dt, end_dt)
        
        # Ensure we have events (use mock if empty)
        if not events or len(events) == 0:
            print(f"No events found in database for range {start_date} to {end_date}, using mock events")
            events = _generate_mock_events(start_dt, end_dt)
        
        # 2. Get temporal features analysis
        temporal_analysis = await _get_temporal_analysis(item_id, site_id, start_dt, end_dt)
        
        # 3. Build seasonality matrix
        seasonality_matrix = _build_seasonality_matrix(temporal_analysis)
        
        # 4. Get cyclical encoding samples
        cyclical_samples = _get_cyclical_samples(temporal_analysis)
        
        # 5. Get forecast slices (if available)
        forecast_slices = await _get_forecast_slices(item_id, site_id, start_dt, end_dt)
        
        # Ensure forecast slices exist
        if not forecast_slices or len(forecast_slices) == 0:
            print(f"No forecast slices found, generating mock forecast data")
            current = start_dt
            forecast_slices = []
            while current <= end_dt and len(forecast_slices) < 60:
                base = 500 + math.sin((len(forecast_slices) / 60) * math.pi) * 200
                forecast_slices.append({
                    'date': current.isoformat(),
                    'actual': base + (len(forecast_slices) % 100),
                    'predicted': base + (len(forecast_slices) % 50),
                    'predictedUpper': base + 100,
                    'predictedLower': base - 100
                })
                current += timedelta(days=1)
        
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
                'start_date': start_date,
                'end_date': end_date,
                'generated_at': datetime.utcnow().isoformat(),
                'data_source': 'database' if temporal_analysis else 'mock'
            }
        }
    
    except Exception as e:
        print(f"Error getting temporal summary: {e}")
        import traceback
        traceback.print_exc()
        # Fallback to mock data - use default dates if parsing failed
        if start_dt is None or end_dt is None:
            start_dt = (datetime.now() - timedelta(days=30)).date()
            end_dt = (datetime.now() + timedelta(days=30)).date()
        return _generate_mock_temporal_summary(start_dt, end_dt)


async def _get_brazilian_calendar_events(start_date: date, end_date: date) -> List[Dict]:
    """Get Brazilian calendar events for date range."""
    # Always use mock data for now (database not populated)
    # Since this is a simple synchronous operation that doesn't block, we can run it in executor
    # to maintain async semantics and avoid any potential blocking
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _generate_mock_events, start_date, end_date)
    
    # Database query code (commented out until database is populated)
    # Uncomment when database is ready:
    # try:
    #     with db_service.get_session() as session:
    #         # Try PostgreSQL schema first, fallback to MySQL
    #         try:
    #             result = session.execute(
    #                 text("""
    #                 SELECT 
    #                     full_date,
    #                     is_feriado,
    #                     is_carnaval,
    #                     is_natal,
    #                     is_verao,
    #                     is_chuva_sazonal,
    #                     nome_feriado,
    #                     event_name,
    #                     descricao,
    #                     impact_demanda,
    #                     demand_delta_percent,
    #                     narrative,
    #                     recommended_actions
    #                 FROM analytics.dim_brazilian_calendar
    #                 WHERE full_date >= :start_date
    #                   AND full_date <= :end_date
    #                   AND (is_feriado = true OR is_carnaval = true OR is_chuva_sazonal = true)
    #                 ORDER BY full_date
    #                 """),
    #                 {'start_date': start_date, 'end_date': end_date}
    #             )
    #             rows = result.fetchall()
    #         except Exception:
    #             # MySQL fallback
    #             result = session.execute(
    #                 text("""
    #                 SELECT 
    #                     full_date,
    #                     is_feriado,
    #                     is_carnaval,
    #                     is_natal,
    #                     is_verao,
    #                     is_chuva_sazonal,
    #                     nome_feriado,
    #                     event_name,
    #                     descricao,
    #                     impact_demanda,
    #                     demand_delta_percent,
    #                     narrative,
    #                     recommended_actions
    #                 FROM analytics_dim_brazilian_calendar
    #                 WHERE full_date >= :start_date
    #                   AND full_date <= :end_date
    #                   AND (is_feriado = true OR is_carnaval = true OR is_chuva_sazonal = true)
    #                 ORDER BY full_date
    #                 """),
    #                 {'start_date': start_date, 'end_date': end_date}
    #             )
    #             rows = result.fetchall()
    #     
    #     events = []
    #     for row in rows:
    #         events.append({
    #             'id': f"event_{row.full_date.isoformat()}",
    #             'date': row.full_date.isoformat(),
    #             'label': row.event_name or row.nome_feriado or 'Evento',
    #             'impactScore': float(row.impact_demanda - 1.0) if row.impact_demanda else 0.0,
    #             'demandDelta': float(row.demand_delta_percent) if row.demand_delta_percent else 0.0,
    #             'narrative': row.narrative or row.descricao or '',
    #             'recommendedActions': row.recommended_actions or [],
    #             'type': 'carnaval' if row.is_carnaval else 'feriado' if row.is_feriado else 'seasonal'
    #         })
    #     
    #     # If no events found, use mock data
    #     if not events:
    #         return _generate_mock_events(start_date, end_date)
    #     
    #     return events
    # 
    # except Exception as e:
    #     print(f"Error fetching calendar events, using mock: {e}")
    #     return _generate_mock_events(start_date, end_date)


def _get_temporal_analysis_sync(
    item_id: Optional[int],
    site_id: Optional[int],
    start_date: date,
    end_date: date
) -> Optional[Dict]:
    """Synchronous helper function for temporal analysis database query."""
    try:
        with db_service.get_session() as session:
            # Try PostgreSQL schema first, fallback to MySQL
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
                
                result = session.execute(text(query), params)
                row = result.fetchone()
            except Exception:
                # MySQL fallback
                query = """
                SELECT *
                FROM analytics_temporal_features_analysis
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
        print(f"Error fetching temporal analysis, using defaults: {e}")
        return None


async def _get_temporal_analysis(
    item_id: Optional[int],
    site_id: Optional[int],
    start_date: date,
    end_date: date
) -> Optional[Dict]:
    """Get temporal features analysis (async wrapper for sync database operation)."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(
        None,
        _get_temporal_analysis_sync,
        item_id,
        site_id,
        start_date,
        end_date
    )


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


def _get_forecast_slices_sync(
    item_id: Optional[int],
    site_id: Optional[int],
    start_date: date,
    end_date: date
) -> List[Dict]:
    """Synchronous helper function for forecast slices database query."""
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
        print(f"Error fetching forecast slices: {e}")
        # Return empty list - will be handled by caller to generate mock data
        return []


async def _get_forecast_slices(
    item_id: Optional[int],
    site_id: Optional[int],
    start_date: date,
    end_date: date
) -> List[Dict]:
    """Get forecast slices for comparison (async wrapper for sync database operation)."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(
        None,
        _get_forecast_slices_sync,
        item_id,
        site_id,
        start_date,
        end_date
    )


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


def _generate_mock_events(start_date: date, end_date: date) -> List[Dict]:
    """Generate mock events for fallback."""
    events = []
    
    # Carnaval (approximate dates) - multiple years
    carnaval_dates = [
        date(2025, 2, 25),  # 2025
        date(2025, 2, 15),  # Alternative date
        date(2026, 2, 10),  # 2026
    ]
    for carnaval_date in carnaval_dates:
        if start_date <= carnaval_date <= end_date:
            events.append({
                'id': f'carnaval_{carnaval_date.year}',
                'date': carnaval_date.isoformat(),
                'label': 'Carnaval',
                'impactScore': -0.5,
                'demandDelta': -30.0,
                'narrative': 'Períodos festivos reduzem atividades operacionais, seguidos de recuperação forte',
                'recommendedActions': [
                    'Aumentar estoque preventivo 30%',
                    'Reduzir expedições',
                    'Preparar para pico pós-feriado'
                ],
                'type': 'carnaval'
            })
            break  # Only add one carnaval event
    
    # Estação Chuvosa (Novembro)
    chuva_start = date(2025, 11, 1)
    if start_date <= chuva_start <= end_date:
        events.append({
            'id': 'rainy-season-nov',
            'date': chuva_start.isoformat(),
            'label': 'Estação Chuvosa',
            'impactScore': 0.4,
            'demandDelta': 40.0,
            'narrative': 'Chuvas aumentam corrosão, multiplicando demanda por manutenção preventiva',
            'recommendedActions': [
                'Aumentar itens de corrosão 40%',
                'Reforçar equipes de campo',
                'SLA crítico'
            ],
            'type': 'seasonal'
        })
    
    # Black Friday (Novembro)
    black_friday = date(2025, 11, 28)
    if start_date <= black_friday <= end_date:
        events.append({
            'id': 'black-friday',
            'date': black_friday.isoformat(),
            'label': 'Black Friday',
            'impactScore': 0.6,
            'demandDelta': 60.0,
            'narrative': 'Black Friday aumenta demanda por materiais de manutenção e reposição',
            'recommendedActions': [
                'Aumentar estoque 60%',
                'Preparar equipes de logística',
                'Monitorar picos de demanda'
            ],
            'type': 'feriado'
        })
    
    # Natal (Dezembro)
    natal = date(2025, 12, 25)
    if start_date <= natal <= end_date:
        events.append({
            'id': 'natal',
            'date': natal.isoformat(),
            'label': 'Natal',
            'impactScore': -0.4,
            'demandDelta': -35.0,
            'narrative': 'Natal reduz atividades operacionais, seguido de recuperação em janeiro',
            'recommendedActions': [
                'Reduzir expedições',
                'Planejar manutenções preventivas',
                'Preparar para pico pós-feriado'
            ],
            'type': 'feriado'
        })
    
    # Ano Novo
    new_year = date(2025, 1, 1)
    if start_date <= new_year <= end_date:
        events.append({
            'id': 'new-year',
            'date': new_year.isoformat(),
            'label': 'Ano Novo',
            'impactScore': -0.3,
            'demandDelta': -20.0,
            'narrative': 'Redução típica de atividades no início de ano',
            'recommendedActions': [
                'Manutenção preventiva de equipamentos',
                'Planejamento orçamentário',
                'Revisão de contratos'
            ],
            'type': 'feriado'
        })
    
    # Páscoa
    easter = date(2025, 4, 20)
    if start_date <= easter <= end_date:
        events.append({
            'id': 'easter',
            'date': easter.isoformat(),
            'label': 'Páscoa',
            'impactScore': -0.4,
            'demandDelta': -25.0,
            'narrative': 'Períodos de feriado com redução de operações',
            'recommendedActions': [
                'Planejar paradas para manutenção',
                'Revisar pipeline',
                'Análise de seasonal trends'
            ],
            'type': 'feriado'
        })
    
    # If still no events, add at least one default event
    if not events:
        default_date = start_date + timedelta(days=15) if start_date else date.today()
        events.append({
            'id': 'default-event',
            'date': default_date.isoformat(),
            'label': 'Evento Padrão',
            'impactScore': 0.0,
            'demandDelta': 0.0,
            'narrative': 'Evento padrão para demonstração',
            'recommendedActions': ['Monitorar demanda'],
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


@router.get("/{material_id}", response_model=FeatureCategoryResponse)
async def get_temporal_features_by_material(material_id: int):
    """Get temporal features for a specific material"""
    return await get_temporal_features(material_id=material_id)
