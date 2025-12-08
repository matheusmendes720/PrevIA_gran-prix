"""
Temporal Feature Calculator Service
Calculates temporal features for materials based on historical demand.
"""

from datetime import date, timedelta
from typing import Dict, List, Optional
import math
import json
from sqlalchemy import text

from backend.services.database_service import db_service


class TemporalFeatureCalculator:
    """
    Calculate temporal features for materials based on historical demand.
    """
    
    def __init__(self):
        self.db = db_service
    
    def calculate_temporal_features(
        self,
        item_id: int,
        site_id: Optional[int] = None,
        analysis_date: Optional[date] = None
    ) -> Dict:
        """
        Calculate all temporal features for a material.
        
        Returns:
            Dictionary with all temporal features
        """
        if not analysis_date:
            analysis_date = date.today()
        
        # Get historical demand data
        demand_data = self._get_historical_demand(item_id, site_id, analysis_date)
        
        if not demand_data or len(demand_data) == 0:
            return self._generate_default_features(item_id, site_id, analysis_date)
        
        # Calculate features
        features = {
            'item_id': item_id,
            'site_id': site_id,
            'analysis_date': analysis_date,
            'seasonality_factor_monthly': self._calculate_monthly_seasonality(demand_data),
            'seasonality_factor_weekly': self._calculate_weekly_seasonality(demand_data),
            'seasonality_strength': self._calculate_seasonality_strength(demand_data),
            'weekday_avg_demand': self._calculate_weekday_averages(demand_data),
            'weekday_volatility': self._calculate_weekday_volatility(demand_data),
            'weekend_boost_factor': self._calculate_weekend_boost(demand_data),
            'trend_component': self._calculate_trend(demand_data),
            'seasonal_component': self._calculate_seasonal_component(demand_data),
            'residual_component': self._calculate_residual(demand_data),
            'decomposition_quality_score': self._calculate_decomposition_quality(demand_data),
            'lag_7d_avg': self._calculate_lag_average(demand_data, 7),
            'lag_30d_avg': self._calculate_lag_average(demand_data, 30),
            'lag_90d_avg': self._calculate_lag_average(demand_data, 90),
            'rolling_mean_7d': self._calculate_rolling_mean(demand_data, 7),
            'rolling_mean_30d': self._calculate_rolling_mean(demand_data, 30),
            'rolling_std_30d': self._calculate_rolling_std(demand_data, 30),
            'holiday_impact_multiplier': self._calculate_holiday_impact(demand_data),
            'carnaval_impact': self._calculate_carnaval_impact(demand_data),
            'natal_impact': self._calculate_natal_impact(demand_data),
            'computed_at': date.today(),
            'model_version': 'v1.0'
        }
        
        return features
    
    def _get_historical_demand(
        self,
        item_id: int,
        site_id: Optional[int],
        end_date: date,
        days: int = 365
    ) -> List[Dict]:
        """Get historical demand data."""
        start_date = end_date - timedelta(days=days)
        
        query = """
        SELECT 
            d.full_date,
            d.quantity,
            c.month,
            c.weekday,
            c.is_weekend,
            c.is_holiday,
            c.is_carnaval,
            c.is_natal,
            c.is_verao,
            c.is_chuva_sazonal
        FROM core.fact_demand_daily d
        JOIN core.dim_calendar c ON d.full_date = c.full_date
        WHERE d.item_id = :item_id
          AND d.full_date >= :start_date
          AND d.full_date < :end_date
        """
        
        params = {
            'item_id': item_id,
            'start_date': start_date,
            'end_date': end_date
        }
        
        if site_id:
            query += " AND d.site_id = :site_id"
            params['site_id'] = site_id
        
        query += " ORDER BY d.full_date"
        
        try:
            with self.db.get_session() as session:
                result = session.execute(text(query), params)
                rows = result.fetchall()
            
            return [dict(row._mapping) for row in rows] if rows else []
        except Exception as e:
            print(f"Error fetching historical demand: {e}")
            return []
    
    def _calculate_monthly_seasonality(self, demand_data: List[Dict]) -> Dict[int, float]:
        """Calculate monthly seasonality factors."""
        if not demand_data:
            return {i: 1.0 for i in range(1, 13)}
        
        # Group by month
        monthly_totals = {}
        monthly_counts = {}
        
        for row in demand_data:
            month = row.get('month', 1)
            quantity = float(row.get('quantity', 0))
            
            if month not in monthly_totals:
                monthly_totals[month] = 0.0
                monthly_counts[month] = 0
            
            monthly_totals[month] += quantity
            monthly_counts[month] += 1
        
        # Calculate averages
        monthly_avg = {}
        for month in range(1, 13):
            if month in monthly_totals and monthly_counts[month] > 0:
                monthly_avg[month] = monthly_totals[month] / monthly_counts[month]
            else:
                monthly_avg[month] = 0.0
        
        # Calculate overall average
        overall_avg = sum(monthly_avg.values()) / 12 if monthly_avg else 1.0
        
        # Calculate seasonality factors
        seasonality = {}
        for month in range(1, 13):
            if overall_avg > 0:
                seasonality[month] = float(monthly_avg.get(month, 0.0) / overall_avg)
            else:
                seasonality[month] = 1.0
        
        return seasonality
    
    def _calculate_weekly_seasonality(self, demand_data: List[Dict]) -> Dict[int, float]:
        """Calculate weekday seasonality factors."""
        if not demand_data:
            return {i: 1.0 for i in range(7)}
        
        # Group by weekday
        weekday_totals = {}
        weekday_counts = {}
        
        for row in demand_data:
            weekday = row.get('weekday', 0)
            quantity = float(row.get('quantity', 0))
            
            if weekday not in weekday_totals:
                weekday_totals[weekday] = 0.0
                weekday_counts[weekday] = 0
            
            weekday_totals[weekday] += quantity
            weekday_counts[weekday] += 1
        
        # Calculate averages
        weekday_avg = {}
        for weekday in range(7):
            if weekday in weekday_totals and weekday_counts[weekday] > 0:
                weekday_avg[weekday] = weekday_totals[weekday] / weekday_counts[weekday]
            else:
                weekday_avg[weekday] = 0.0
        
        # Calculate overall average
        overall_avg = sum(weekday_avg.values()) / 7 if weekday_avg else 1.0
        
        # Calculate seasonality factors
        seasonality = {}
        for weekday in range(7):
            if overall_avg > 0:
                seasonality[weekday] = float(weekday_avg.get(weekday, 0.0) / overall_avg)
            else:
                seasonality[weekday] = 1.0
        
        return seasonality
    
    def _calculate_seasonality_strength(self, demand_data: List[Dict]) -> float:
        """Calculate how strong seasonality is (0-1)."""
        if not demand_data:
            return 0.0
        
        monthly_seasonality = self._calculate_monthly_seasonality(demand_data)
        values = list(monthly_seasonality.values())
        
        # Coefficient of variation
        mean_val = sum(values) / len(values)
        variance = sum((v - mean_val) ** 2 for v in values) / len(values)
        std_dev = math.sqrt(variance)
        cv = std_dev / mean_val if mean_val > 0 else 0
        
        # Normalize to 0-1
        return min(cv, 1.0)
    
    def _calculate_weekday_averages(self, demand_data: List[Dict]) -> Dict[int, float]:
        """Calculate average demand per weekday."""
        if not demand_data:
            return {i: 0.0 for i in range(7)}
        
        weekday_totals = {}
        weekday_counts = {}
        
        for row in demand_data:
            weekday = row.get('weekday', 0)
            quantity = float(row.get('quantity', 0))
            
            if weekday not in weekday_totals:
                weekday_totals[weekday] = 0.0
                weekday_counts[weekday] = 0
            
            weekday_totals[weekday] += quantity
            weekday_counts[weekday] += 1
        
        averages = {}
        for weekday in range(7):
            if weekday in weekday_totals and weekday_counts[weekday] > 0:
                averages[weekday] = float(weekday_totals[weekday] / weekday_counts[weekday])
            else:
                averages[weekday] = 0.0
        
        return averages
    
    def _calculate_weekday_volatility(self, demand_data: List[Dict]) -> Dict[int, float]:
        """Calculate standard deviation per weekday."""
        if not demand_data:
            return {i: 0.0 for i in range(7)}
        
        # Group by weekday
        weekday_values = {i: [] for i in range(7)}
        
        for row in demand_data:
            weekday = row.get('weekday', 0)
            quantity = float(row.get('quantity', 0))
            weekday_values[weekday].append(quantity)
        
        # Calculate standard deviation
        volatility = {}
        for weekday in range(7):
            values = weekday_values[weekday]
            if len(values) > 1:
                mean = sum(values) / len(values)
                variance = sum((v - mean) ** 2 for v in values) / len(values)
                volatility[weekday] = float(math.sqrt(variance))
            else:
                volatility[weekday] = 0.0
        
        return volatility
    
    def _calculate_weekend_boost(self, demand_data: List[Dict]) -> float:
        """Calculate weekend vs weekday multiplier."""
        if not demand_data:
            return 1.0
        
        weekend_total = 0.0
        weekend_count = 0
        weekday_total = 0.0
        weekday_count = 0
        
        for row in demand_data:
            quantity = float(row.get('quantity', 0))
            is_weekend = row.get('is_weekend', False)
            
            if is_weekend:
                weekend_total += quantity
                weekend_count += 1
            else:
                weekday_total += quantity
                weekday_count += 1
        
        weekend_avg = weekend_total / weekend_count if weekend_count > 0 else 0.0
        weekday_avg = weekday_total / weekday_count if weekday_count > 0 else 1.0
        
        return float(weekend_avg / weekday_avg) if weekday_avg > 0 else 1.0
    
    def _calculate_trend(self, demand_data: List[Dict]) -> float:
        """Calculate long-term trend component."""
        if not demand_data or len(demand_data) < 30:
            return 0.0
        
        # Simple linear regression
        sorted_data = sorted(demand_data, key=lambda x: x.get('full_date', date.today()))
        n = len(sorted_data)
        x = list(range(n))
        y = [float(row.get('quantity', 0)) for row in sorted_data]
        
        sum_x = sum(x)
        sum_y = sum(y)
        sum_xy = sum(x[i] * y[i] for i in range(n))
        sum_x2 = sum(x[i] ** 2 for i in range(n))
        
        denominator = n * sum_x2 - sum_x ** 2
        slope = (n * sum_xy - sum_x * sum_y) / denominator if denominator != 0 else 0
        
        return float(slope)
    
    def _calculate_seasonal_component(self, demand_data: List[Dict]) -> float:
        """Calculate seasonal pattern component."""
        if not demand_data:
            return 0.0
        
        monthly_seasonality = self._calculate_monthly_seasonality(demand_data)
        current_month = date.today().month
        
        return float(monthly_seasonality.get(current_month, 1.0))
    
    def _calculate_residual(self, demand_data: List[Dict]) -> float:
        """Calculate residual (unexplained variance)."""
        if not demand_data:
            return 0.0
        
        quantities = [float(row.get('quantity', 0)) for row in demand_data]
        mean = sum(quantities) / len(quantities) if quantities else 0.0
        variance = sum((q - mean) ** 2 for q in quantities) / len(quantities) if quantities else 0.0
        
        return float(variance)
    
    def _calculate_decomposition_quality(self, demand_data: List[Dict]) -> float:
        """Calculate R² of decomposition."""
        if not demand_data or len(demand_data) < 30:
            return 0.0
        
        # Simplified R² calculation
        quantities = [float(row.get('quantity', 0)) for row in demand_data]
        y_mean = sum(quantities) / len(quantities) if quantities else 0.0
        
        ss_res = sum((q - y_mean) ** 2 for q in quantities)
        ss_tot = sum((q - y_mean) ** 2 for q in quantities)
        
        r2 = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0.0
        return float(max(0.0, min(1.0, r2)))
    
    def _calculate_lag_average(self, demand_data: List[Dict], days: int) -> float:
        """Calculate lag average (last N days)."""
        if not demand_data:
            return 0.0
        
        sorted_data = sorted(demand_data, key=lambda x: x.get('full_date', date.today()), reverse=True)
        recent = sorted_data[:days]
        
        if not recent:
            return 0.0
        
        total = sum(float(row.get('quantity', 0)) for row in recent)
        return float(total / len(recent))
    
    def _calculate_rolling_mean(self, demand_data: List[Dict], window: int) -> float:
        """Calculate rolling mean."""
        if not demand_data:
            return 0.0
        
        sorted_data = sorted(demand_data, key=lambda x: x.get('full_date', date.today()), reverse=True)
        recent = sorted_data[:window]
        
        if not recent:
            return 0.0
        
        total = sum(float(row.get('quantity', 0)) for row in recent)
        return float(total / len(recent))
    
    def _calculate_rolling_std(self, demand_data: List[Dict], window: int) -> float:
        """Calculate rolling standard deviation."""
        if not demand_data:
            return 0.0
        
        sorted_data = sorted(demand_data, key=lambda x: x.get('full_date', date.today()), reverse=True)
        recent = sorted_data[:window]
        
        if not recent or len(recent) < 2:
            return 0.0
        
        quantities = [float(row.get('quantity', 0)) for row in recent]
        mean = sum(quantities) / len(quantities)
        variance = sum((q - mean) ** 2 for q in quantities) / len(quantities)
        
        return float(math.sqrt(variance))
    
    def _calculate_holiday_impact(self, demand_data: List[Dict]) -> float:
        """Calculate holiday impact multiplier."""
        if not demand_data:
            return 1.0
        
        holiday_total = 0.0
        holiday_count = 0
        non_holiday_total = 0.0
        non_holiday_count = 0
        
        for row in demand_data:
            quantity = float(row.get('quantity', 0))
            is_holiday = row.get('is_holiday', False)
            
            if is_holiday:
                holiday_total += quantity
                holiday_count += 1
            else:
                non_holiday_total += quantity
                non_holiday_count += 1
        
        holiday_avg = holiday_total / holiday_count if holiday_count > 0 else 0.0
        non_holiday_avg = non_holiday_total / non_holiday_count if non_holiday_count > 0 else 1.0
        
        return float(holiday_avg / non_holiday_avg) if non_holiday_avg > 0 else 1.0
    
    def _calculate_carnaval_impact(self, demand_data: List[Dict]) -> float:
        """Calculate Carnaval impact multiplier."""
        if not demand_data:
            return 1.0
        
        carnaval_total = 0.0
        carnaval_count = 0
        non_carnaval_total = 0.0
        non_carnaval_count = 0
        
        for row in demand_data:
            quantity = float(row.get('quantity', 0))
            is_carnaval = row.get('is_carnaval', False)
            
            if is_carnaval:
                carnaval_total += quantity
                carnaval_count += 1
            else:
                non_carnaval_total += quantity
                non_carnaval_count += 1
        
        carnaval_avg = carnaval_total / carnaval_count if carnaval_count > 0 else 0.0
        non_carnaval_avg = non_carnaval_total / non_carnaval_count if non_carnaval_count > 0 else 1.0
        
        return float(carnaval_avg / non_carnaval_avg) if non_carnaval_avg > 0 else 1.0
    
    def _calculate_natal_impact(self, demand_data: List[Dict]) -> float:
        """Calculate Natal impact multiplier."""
        if not demand_data:
            return 1.0
        
        natal_total = 0.0
        natal_count = 0
        non_natal_total = 0.0
        non_natal_count = 0
        
        for row in demand_data:
            quantity = float(row.get('quantity', 0))
            is_natal = row.get('is_natal', False)
            
            if is_natal:
                natal_total += quantity
                natal_count += 1
            else:
                non_natal_total += quantity
                non_natal_count += 1
        
        natal_avg = natal_total / natal_count if natal_count > 0 else 0.0
        non_natal_avg = non_natal_total / non_natal_count if non_natal_count > 0 else 1.0
        
        return float(natal_avg / non_natal_avg) if non_natal_avg > 0 else 1.0
    
    def _generate_default_features(self, item_id: int, site_id: Optional[int], analysis_date: date) -> Dict:
        """Generate default features when no historical data."""
        return {
            'item_id': item_id,
            'site_id': site_id,
            'analysis_date': analysis_date,
            'seasonality_factor_monthly': {i: 1.0 for i in range(1, 13)},
            'seasonality_factor_weekly': {i: 1.0 for i in range(7)},
            'seasonality_strength': 0.0,
            'weekday_avg_demand': {i: 0.0 for i in range(7)},
            'weekday_volatility': {i: 0.0 for i in range(7)},
            'weekend_boost_factor': 1.0,
            'trend_component': 0.0,
            'seasonal_component': 1.0,
            'residual_component': 0.0,
            'decomposition_quality_score': 0.0,
            'lag_7d_avg': 0.0,
            'lag_30d_avg': 0.0,
            'lag_90d_avg': 0.0,
            'rolling_mean_7d': 0.0,
            'rolling_mean_30d': 0.0,
            'rolling_std_30d': 0.0,
            'holiday_impact_multiplier': 1.0,
            'carnaval_impact': 1.0,
            'natal_impact': 1.0,
            'computed_at': date.today(),
            'model_version': 'v1.0'
        }
    
    def save_temporal_features(self, features: Dict):
        """Save calculated features to database."""
        try:
            with self.db.get_session() as session:
                session.execute(
                    text("""
                    INSERT INTO analytics.temporal_features_analysis (
                        item_id, site_id, analysis_date,
                        seasonality_factor_monthly, seasonality_factor_weekly,
                        seasonality_strength, weekday_avg_demand, weekday_volatility,
                        weekend_boost_factor, trend_component, seasonal_component,
                        residual_component, decomposition_quality_score,
                        lag_7d_avg, lag_30d_avg, lag_90d_avg,
                        rolling_mean_7d, rolling_mean_30d, rolling_std_30d,
                        holiday_impact_multiplier, carnaval_impact, natal_impact,
                        computed_at, model_version
                    ) VALUES (
                        :item_id, :site_id, :analysis_date,
                        :seasonality_factor_monthly, :seasonality_factor_weekly,
                        :seasonality_strength, :weekday_avg_demand, :weekday_volatility,
                        :weekend_boost_factor, :trend_component, :seasonal_component,
                        :residual_component, :decomposition_quality_score,
                        :lag_7d_avg, :lag_30d_avg, :lag_90d_avg,
                        :rolling_mean_7d, :rolling_mean_30d, :rolling_std_30d,
                        :holiday_impact_multiplier, :carnaval_impact, :natal_impact,
                        :computed_at, :model_version
                    )
                    ON CONFLICT (item_id, site_id, analysis_date) DO UPDATE SET
                        seasonality_factor_monthly = EXCLUDED.seasonality_factor_monthly,
                        seasonality_factor_weekly = EXCLUDED.seasonality_factor_weekly,
                        seasonality_strength = EXCLUDED.seasonality_strength,
                        weekday_avg_demand = EXCLUDED.weekday_avg_demand,
                        weekday_volatility = EXCLUDED.weekday_volatility,
                        weekend_boost_factor = EXCLUDED.weekend_boost_factor,
                        trend_component = EXCLUDED.trend_component,
                        seasonal_component = EXCLUDED.seasonal_component,
                        residual_component = EXCLUDED.residual_component,
                        decomposition_quality_score = EXCLUDED.decomposition_quality_score,
                        lag_7d_avg = EXCLUDED.lag_7d_avg,
                        lag_30d_avg = EXCLUDED.lag_30d_avg,
                        lag_90d_avg = EXCLUDED.lag_90d_avg,
                        rolling_mean_7d = EXCLUDED.rolling_mean_7d,
                        rolling_mean_30d = EXCLUDED.rolling_mean_30d,
                        rolling_std_30d = EXCLUDED.rolling_std_30d,
                        holiday_impact_multiplier = EXCLUDED.holiday_impact_multiplier,
                        carnaval_impact = EXCLUDED.carnaval_impact,
                        natal_impact = EXCLUDED.natal_impact,
                        computed_at = EXCLUDED.computed_at,
                        model_version = EXCLUDED.model_version
                    """),
                    {
                        'item_id': features['item_id'],
                        'site_id': features.get('site_id'),
                        'analysis_date': features['analysis_date'],
                        'seasonality_factor_monthly': json.dumps(features['seasonality_factor_monthly']),
                        'seasonality_factor_weekly': json.dumps(features['seasonality_factor_weekly']),
                        'seasonality_strength': features.get('seasonality_strength', 0.0),
                        'weekday_avg_demand': json.dumps(features['weekday_avg_demand']),
                        'weekday_volatility': json.dumps(features['weekday_volatility']),
                        'weekend_boost_factor': features.get('weekend_boost_factor', 1.0),
                        'trend_component': features.get('trend_component', 0.0),
                        'seasonal_component': features.get('seasonal_component', 1.0),
                        'residual_component': features.get('residual_component', 0.0),
                        'decomposition_quality_score': features.get('decomposition_quality_score', 0.0),
                        'lag_7d_avg': features.get('lag_7d_avg', 0.0),
                        'lag_30d_avg': features.get('lag_30d_avg', 0.0),
                        'lag_90d_avg': features.get('lag_90d_avg', 0.0),
                        'rolling_mean_7d': features.get('rolling_mean_7d', 0.0),
                        'rolling_mean_30d': features.get('rolling_mean_30d', 0.0),
                        'rolling_std_30d': features.get('rolling_std_30d', 0.0),
                        'holiday_impact_multiplier': features.get('holiday_impact_multiplier', 1.0),
                        'carnaval_impact': features.get('carnaval_impact', 1.0),
                        'natal_impact': features.get('natal_impact', 1.0),
                        'computed_at': features.get('computed_at', date.today()),
                        'model_version': features.get('model_version', 'v1.0')
                    }
                )
                session.commit()
                print(f"✅ Saved temporal features for item_id={features['item_id']}, site_id={features.get('site_id')}")
        except Exception as e:
            print(f"❌ Error saving temporal features: {e}")
            import traceback
            traceback.print_exc()

