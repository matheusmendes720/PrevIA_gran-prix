# 🚀 Fullstack Integration Scaffold: Temporal Features
## Progressive Step-by-Step Implementation Guide

**Version:** 1.0.0  
**Date:** 2025-11-18  
**Status:** 📋 **IMPLEMENTATION GUIDE**  
**Feature:** Temporal Features Dashboard - Complete Fullstack Integration

---

## 📊 Executive Summary

This document provides a **complete, step-by-step scaffold** for integrating the temporal features HTML dashboard into a production-ready fullstack application. It merges:

- ✅ **Initial Plans**: `specs_features_temporal.md`, `features_temporal_breakdown.md`
- ✅ **HTML Prototype**: `index.html` (1180 lines)
- ✅ **Database Design**: `DATABASE_DESIGN_SPEC.md` (Table 16: Temporal Features Analysis)
- ✅ **Integration Report**: `FULLSTACK_INTEGRATION_REPORT.md` (current state)
- ✅ **React Implementation**: `frontend/src/app/features/temporal/page.tsx` (existing)

**Goal**: Progressively activate each sub-tab/component with complete database integration, one step at a time.

---

## 🎯 Integration Strategy

### Progressive Activation Approach

```
Phase 1: Database Foundation
    ↓
Phase 2: Backend API Enhancement
    ↓
Phase 3: Frontend Component Integration
    ↓
Phase 4: Data Flow Completion
    ↓
Phase 5: Sub-tab Activation (One at a time)
    ↓
Phase 6: Testing & Optimization
```

### Sub-tab Activation Order

1. **Hero Summary** (Simplest, no complex queries)
2. **Event Timeline** (Calendar data integration)
3. **Seasonality Heatmap** (Aggregation queries)
4. **Cyclical Encoding** (Feature calculation)
5. **Forecast Comparison** (ML model integration)
6. **Action Playbook** (Prescriptive recommendations)

---

## 📐 Phase 1: Database Foundation

### Step 1.1: Create Core Tables

**Priority**: CRITICAL  
**Estimated Time**: 2-3 hours

#### 1.1.1: Calendar Dimension (if not exists)

```sql
-- File: backend/data/migrations/001_create_calendar_dimension.sql

-- Ensure calendar dimension exists (from DATABASE_DESIGN_SPEC.md)
CREATE TABLE IF NOT EXISTS core.dim_calendar (
  date_id SERIAL PRIMARY KEY,
  full_date DATE UNIQUE NOT NULL,
  year SMALLINT NOT NULL,
  month SMALLINT NOT NULL CHECK (month BETWEEN 1 AND 12),
  quarter SMALLINT NOT NULL CHECK (quarter BETWEEN 1 AND 4),
  weekday SMALLINT NOT NULL CHECK (weekday BETWEEN 0 AND 6),
  day_of_month SMALLINT NOT NULL,
  week_of_year SMALLINT NOT NULL,
  day_of_year SMALLINT NOT NULL,
  is_weekend BOOLEAN NOT NULL DEFAULT false,
  is_holiday BOOLEAN NOT NULL DEFAULT false,
  holiday_name TEXT,
  holiday_type TEXT CHECK (holiday_type IN ('NACIONAL', 'REGIONAL', 'MUNICIPAL', NULL)),
  is_carnaval BOOLEAN DEFAULT false,
  is_natal BOOLEAN DEFAULT false,
  is_verao BOOLEAN DEFAULT false,
  is_chuva_sazonal BOOLEAN DEFAULT false,
  fiscal_year SMALLINT,
  fiscal_quarter SMALLINT,
  seasonality_factor DECIMAL(5,4) DEFAULT 1.0,
  demand_multiplier DECIMAL(5,4) DEFAULT 1.0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT chk_date_valid CHECK (full_date >= '2020-01-01')
);

CREATE INDEX IF NOT EXISTS ix_dim_calendar_date ON core.dim_calendar(full_date);
CREATE INDEX IF NOT EXISTS ix_dim_calendar_year_month ON core.dim_calendar(year, month);
CREATE INDEX IF NOT EXISTS ix_dim_calendar_weekday ON core.dim_calendar(weekday) WHERE is_weekend = false;
CREATE INDEX IF NOT EXISTS ix_dim_calendar_holiday ON core.dim_calendar(is_holiday) WHERE is_holiday = true;
```

**Checklist:**
- [ ] Run migration script
- [ ] Verify table creation
- [ ] Verify indexes created
- [ ] Test date range queries

---

#### 1.1.2: Temporal Features Analysis Table

```sql
-- File: backend/data/migrations/002_create_temporal_features_analysis.sql

CREATE TABLE IF NOT EXISTS analytics.temporal_features_analysis (
  analysis_id BIGSERIAL PRIMARY KEY,
  item_id INT NOT NULL REFERENCES core.dim_item(item_id),
  site_id INT REFERENCES core.dim_site(site_id),
  analysis_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  
  -- Seasonality Metrics
  seasonality_factor_monthly JSONB,
  seasonality_factor_weekly JSONB,
  seasonality_strength NUMERIC(5,4),
  
  -- Weekday Trends
  weekday_avg_demand JSONB,
  weekday_volatility JSONB,
  weekend_boost_factor NUMERIC(5,4),
  
  -- Forecast Decomposition
  trend_component NUMERIC(18,4),
  seasonal_component NUMERIC(18,4),
  residual_component NUMERIC(18,4),
  decomposition_quality_score NUMERIC(5,4),
  
  -- Lag Features
  lag_7d_avg NUMERIC(18,4),
  lag_30d_avg NUMERIC(18,4),
  lag_90d_avg NUMERIC(18,4),
  rolling_mean_7d NUMERIC(18,4),
  rolling_mean_30d NUMERIC(18,4),
  rolling_std_30d NUMERIC(18,4),
  
  -- Holiday Effects
  holiday_impact_multiplier NUMERIC(5,4),
  carnaval_impact NUMERIC(5,4),
  natal_impact NUMERIC(5,4),
  
  -- Metadata
  computed_at TIMESTAMP NOT NULL,
  model_version TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS ix_temporal_item_site_date ON analytics.temporal_features_analysis(item_id, site_id, analysis_date);
CREATE INDEX IF NOT EXISTS ix_temporal_analysis_date ON analytics.temporal_features_analysis(analysis_date DESC);
CREATE INDEX IF NOT EXISTS gin_temporal_seasonality_monthly ON analytics.temporal_features_analysis USING GIN (seasonality_factor_monthly);
```

**Checklist:**
- [ ] Run migration script
- [ ] Verify foreign key constraints
- [ ] Verify JSONB indexes
- [ ] Test JSONB queries

---

#### 1.1.3: Brazilian Calendar Table (Enhanced)

```sql
-- File: backend/data/migrations/003_create_brazilian_calendar.sql

CREATE TABLE IF NOT EXISTS analytics.dim_brazilian_calendar (
  calendar_id SERIAL PRIMARY KEY,
  full_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  
  -- Holiday Flags
  is_feriado BOOLEAN DEFAULT false,
  is_carnaval BOOLEAN DEFAULT false,
  is_natal BOOLEAN DEFAULT false,
  is_verao BOOLEAN DEFAULT false,
  is_chuva_sazonal BOOLEAN DEFAULT false,
  
  -- Event Details
  nome_feriado TEXT,
  feriado TEXT, -- Alias for nome_feriado
  event_name TEXT,
  descricao TEXT,
  tipo_feriado TEXT CHECK (tipo_feriado IN ('NACIONAL', 'REGIONAL', 'MUNICIPAL', NULL)),
  
  -- Impact Metrics
  impact_demanda DECIMAL(5,4) DEFAULT 1.0, -- Multiplier: 0.5 to 2.0
  demand_delta_percent NUMERIC(5,2), -- Percentage change
  
  -- Narrative
  narrative TEXT, -- Human-readable explanation
  recommended_actions TEXT[], -- Array of action strings
  
  -- Metadata
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  UNIQUE (full_date)
);

CREATE INDEX IF NOT EXISTS ix_brazilian_calendar_date ON analytics.dim_brazilian_calendar(full_date);
CREATE INDEX IF NOT EXISTS ix_brazilian_calendar_feriado ON analytics.dim_brazilian_calendar(is_feriado) WHERE is_feriado = true;
CREATE INDEX IF NOT EXISTS ix_brazilian_calendar_carnaval ON analytics.dim_brazilian_calendar(is_carnaval) WHERE is_carnaval = true;
CREATE INDEX IF NOT EXISTS ix_brazilian_calendar_chuva ON analytics.dim_brazilian_calendar(is_chuva_sazonal) WHERE is_chuva_sazonal = true;
```

**Checklist:**
- [ ] Run migration script
- [ ] Verify unique constraint on full_date
- [ ] Test date range queries
- [ ] Verify array column support

---

### Step 1.2: Seed Initial Data

**Priority**: HIGH  
**Estimated Time**: 3-4 hours

#### 1.2.1: Populate Calendar Dimension

```python
# File: backend/scripts/seed_calendar_dimension.py

from datetime import date, timedelta
from backend.services.database_service import db_service
import holidays

def populate_calendar_dimension(start_year=2020, end_year=2030):
    """
    Populate calendar dimension with Brazilian holidays and seasonal indicators.
    """
    br_holidays = holidays.Brazil(years=range(start_year, end_year + 1))
    
    current_date = date(start_year, 1, 1)
    end_date = date(end_year, 12, 31)
    
    records = []
    
    while current_date <= end_date:
        # Calculate date attributes
        year = current_date.year
        month = current_date.month
        quarter = (month - 1) // 3 + 1
        weekday = current_date.weekday()  # 0=Monday, 6=Sunday
        day_of_month = current_date.day
        week_of_year = current_date.isocalendar()[1]
        day_of_year = current_date.timetuple().tm_yday
        
        # Holiday checks
        is_holiday = current_date in br_holidays
        holiday_name = br_holidays.get(current_date)
        
        # Brazilian-specific indicators
        is_carnaval = is_carnaval_period(current_date)
        is_natal = month == 12 and day_of_month >= 20
        is_verao = month in [12, 1, 2]  # Dec, Jan, Feb
        is_chuva_sazonal = month in [5, 6, 7, 8]  # May-Aug (Salvador)
        
        # Seasonality factor (example calculation)
        seasonality_factor = calculate_seasonality_factor(month, weekday)
        demand_multiplier = calculate_demand_multiplier(
            is_holiday, is_carnaval, is_verao, is_chuva_sazonal
        )
        
        records.append({
            'full_date': current_date,
            'year': year,
            'month': month,
            'quarter': quarter,
            'weekday': weekday,
            'day_of_month': day_of_month,
            'week_of_year': week_of_year,
            'day_of_year': day_of_year,
            'is_weekend': weekday >= 5,
            'is_holiday': is_holiday,
            'holiday_name': holiday_name,
            'holiday_type': 'NACIONAL' if is_holiday else None,
            'is_carnaval': is_carnaval,
            'is_natal': is_natal,
            'is_verao': is_verao,
            'is_chuva_sazonal': is_chuva_sazonal,
            'fiscal_year': year,
            'fiscal_quarter': quarter,
            'seasonality_factor': seasonality_factor,
            'demand_multiplier': demand_multiplier
        })
        
        current_date += timedelta(days=1)
    
    # Bulk insert
    with db_service.get_session() as session:
        # Use bulk insert or batch insert
        session.execute(
            """
            INSERT INTO core.dim_calendar (
                full_date, year, month, quarter, weekday, day_of_month,
                week_of_year, day_of_year, is_weekend, is_holiday,
                holiday_name, holiday_type, is_carnaval, is_natal,
                is_verao, is_chuva_sazonal, fiscal_year, fiscal_quarter,
                seasonality_factor, demand_multiplier
            ) VALUES (
                :full_date, :year, :month, :quarter, :weekday, :day_of_month,
                :week_of_year, :day_of_year, :is_weekend, :is_holiday,
                :holiday_name, :holiday_type, :is_carnaval, :is_natal,
                :is_verao, :is_chuva_sazonal, :fiscal_year, :fiscal_quarter,
                :seasonality_factor, :demand_multiplier
            )
            ON CONFLICT (full_date) DO NOTHING
            """,
            records
        )
        session.commit()
    
    print(f"✅ Populated calendar dimension: {len(records)} dates")

def is_carnaval_period(d: date) -> bool:
    """Check if date is during Carnaval period (approximate)."""
    # Carnaval is typically 40 days before Easter
    # This is a simplified check
    easter = calculate_easter(d.year)
    carnaval_start = easter - timedelta(days=47)
    carnaval_end = easter - timedelta(days=40)
    return carnaval_start <= d <= carnaval_end

def calculate_easter(year: int) -> date:
    """Calculate Easter date using algorithm."""
    # Simplified algorithm (use proper algorithm in production)
    # This is a placeholder
    pass

def calculate_seasonality_factor(month: int, weekday: int) -> float:
    """Calculate seasonality factor based on month and weekday."""
    # Example: Higher demand in summer months, lower on weekends
    month_factor = 1.0 + 0.1 * abs(month - 6) / 6  # Peak in June
    weekday_factor = 0.9 if weekday >= 5 else 1.0
    return month_factor * weekday_factor

def calculate_demand_multiplier(is_holiday, is_carnaval, is_verao, is_chuva) -> float:
    """Calculate demand multiplier based on events."""
    multiplier = 1.0
    if is_carnaval:
        multiplier *= 0.7  # Lower demand during Carnaval
    elif is_holiday:
        multiplier *= 0.8
    if is_verao:
        multiplier *= 1.1  # Higher demand in summer
    if is_chuva:
        multiplier *= 1.2  # Higher demand during rainy season
    return multiplier

if __name__ == '__main__':
    populate_calendar_dimension(2020, 2030)
```

**Checklist:**
- [ ] Install `holidays` package: `pip install holidays`
- [ ] Run seed script
- [ ] Verify data populated (check row count)
- [ ] Test date range queries
- [ ] Verify holiday flags correct

---

#### 1.2.2: Populate Brazilian Calendar Events

```python
# File: backend/scripts/seed_brazilian_calendar.py

from datetime import date, timedelta
from backend.services.database_service import db_service

def populate_brazilian_calendar(start_year=2024, end_year=2026):
    """
    Populate Brazilian calendar with major events and narratives.
    """
    events = []
    
    current_date = date(start_year, 1, 1)
    end_date = date(end_year, 12, 31)
    
    while current_date <= end_date:
        # Get calendar data
        with db_service.get_session() as session:
            cal = session.execute(
                "SELECT * FROM core.dim_calendar WHERE full_date = :date",
                {'date': current_date}
            ).fetchone()
        
        if not cal:
            current_date += timedelta(days=1)
            continue
        
        # Create event record
        event = {
            'full_date': current_date,
            'is_feriado': cal.is_holiday,
            'is_carnaval': cal.is_carnaval,
            'is_natal': cal.is_natal,
            'is_verao': cal.is_verao,
            'is_chuva_sazonal': cal.is_chuva_sazonal,
            'nome_feriado': cal.holiday_name,
            'feriado': cal.holiday_name,
            'event_name': cal.holiday_name or get_seasonal_event_name(cal),
            'descricao': get_event_description(cal),
            'tipo_feriado': cal.holiday_type,
            'impact_demanda': cal.demand_multiplier,
            'demand_delta_percent': (cal.demand_multiplier - 1.0) * 100,
            'narrative': generate_narrative(cal),
            'recommended_actions': generate_recommended_actions(cal)
        }
        
        events.append(event)
        current_date += timedelta(days=1)
    
    # Bulk insert
    with db_service.get_session() as session:
        session.execute(
            """
            INSERT INTO analytics.dim_brazilian_calendar (
                full_date, is_feriado, is_carnaval, is_natal, is_verao,
                is_chuva_sazonal, nome_feriado, feriado, event_name,
                descricao, tipo_feriado, impact_demanda, demand_delta_percent,
                narrative, recommended_actions
            ) VALUES (
                :full_date, :is_feriado, :is_carnaval, :is_natal, :is_verao,
                :is_chuva_sazonal, :nome_feriado, :feriado, :event_name,
                :descricao, :tipo_feriado, :impact_demanda, :demand_delta_percent,
                :narrative, :recommended_actions
            )
            ON CONFLICT (full_date) DO UPDATE SET
                is_feriado = EXCLUDED.is_feriado,
                narrative = EXCLUDED.narrative,
                recommended_actions = EXCLUDED.recommended_actions
            """,
            events
        )
        session.commit()
    
    print(f"✅ Populated Brazilian calendar: {len(events)} events")

def get_seasonal_event_name(cal) -> str:
    """Get seasonal event name."""
    if cal.is_chuva_sazonal:
        return "Estação Chuvosa"
    elif cal.is_verao:
        return "Verão"
    elif cal.is_carnaval:
        return "Carnaval"
    return None

def get_event_description(cal) -> str:
    """Generate event description."""
    if cal.is_carnaval:
        return "Período de Carnaval: redução de atividades operacionais"
    elif cal.is_chuva_sazonal:
        return "Estação chuvosa: aumento de demanda por materiais de manutenção"
    elif cal.holiday_name:
        return f"Feriado: {cal.holiday_name}"
    return None

def generate_narrative(cal) -> str:
    """Generate narrative text."""
    narratives = []
    if cal.is_carnaval:
        narratives.append("Carnaval reduz atividades em 30%, mas demanda aumenta 50% antes/depois")
    if cal.is_chuva_sazonal:
        narratives.append("Chuva sazonal aumenta demanda por materiais anti-corrosão em 40%")
    if cal.is_verao:
        narratives.append("Verão aumenta demanda por refrigeração e manutenção preventiva")
    return " | ".join(narratives) if narratives else None

def generate_recommended_actions(cal) -> list:
    """Generate recommended actions."""
    actions = []
    if cal.is_carnaval:
        actions.extend([
            "Aumentar estoque 30% antes do Carnaval",
            "Planejar manutenções preventivas pós-Carnaval"
        ])
    if cal.is_chuva_sazonal:
        actions.extend([
            "Aumentar estoque de materiais anti-corrosão",
            "Acelerar manutenções preventivas antes da chuva"
        ])
    return actions

if __name__ == '__main__':
    populate_brazilian_calendar(2024, 2026)
```

**Checklist:**
- [ ] Run seed script
- [ ] Verify events populated
- [ ] Check narrative and actions populated
- [ ] Test event queries by date range

---

### Step 1.3: Create Temporal Feature Calculation Service

**Priority**: HIGH  
**Estimated Time**: 4-5 hours

```python
# File: backend/services/temporal_feature_calculator.py

from datetime import date, timedelta
from typing import Dict, List, Optional
import math
from backend.services.database_service import db_service
import pandas as pd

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
        
        if demand_data.empty:
            return self._generate_default_features(analysis_date)
        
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
    ) -> pd.DataFrame:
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
        
        with self.db.get_session() as session:
            result = session.execute(query, params)
            rows = result.fetchall()
        
        if not rows:
            return pd.DataFrame()
        
        df = pd.DataFrame(rows, columns=[
            'full_date', 'quantity', 'month', 'weekday',
            'is_weekend', 'is_holiday', 'is_carnaval',
            'is_natal', 'is_verao', 'is_chuva_sazonal'
        ])
        df['full_date'] = pd.to_datetime(df['full_date'])
        
        return df
    
    def _calculate_monthly_seasonality(self, df: pd.DataFrame) -> Dict[int, float]:
        """Calculate monthly seasonality factors."""
        if df.empty:
            return {i: 1.0 for i in range(1, 13)}
        
        monthly_avg = df.groupby('month')['quantity'].mean()
        overall_avg = df['quantity'].mean()
        
        seasonality = {}
        for month in range(1, 13):
            if month in monthly_avg.index:
                seasonality[month] = float(monthly_avg[month] / overall_avg)
            else:
                seasonality[month] = 1.0
        
        return seasonality
    
    def _calculate_weekly_seasonality(self, df: pd.DataFrame) -> Dict[int, float]:
        """Calculate weekday seasonality factors."""
        if df.empty:
            return {i: 1.0 for i in range(7)}
        
        weekday_avg = df.groupby('weekday')['quantity'].mean()
        overall_avg = df['quantity'].mean()
        
        seasonality = {}
        for weekday in range(7):
            if weekday in weekday_avg.index:
                seasonality[weekday] = float(weekday_avg[weekday] / overall_avg)
            else:
                seasonality[weekday] = 1.0
        
        return seasonality
    
    def _calculate_seasonality_strength(self, df: pd.DataFrame) -> float:
        """Calculate how strong seasonality is (0-1)."""
        if df.empty:
            return 0.0
        
        monthly_seasonality = self._calculate_monthly_seasonality(df)
        values = list(monthly_seasonality.values())
        
        # Coefficient of variation
        mean_val = sum(values) / len(values)
        variance = sum((v - mean_val) ** 2 for v in values) / len(values)
        std_dev = math.sqrt(variance)
        cv = std_dev / mean_val if mean_val > 0 else 0
        
        # Normalize to 0-1
        return min(cv, 1.0)
    
    def _calculate_weekday_averages(self, df: pd.DataFrame) -> Dict[int, float]:
        """Calculate average demand per weekday."""
        if df.empty:
            return {i: 0.0 for i in range(7)}
        
        weekday_avg = df.groupby('weekday')['quantity'].mean()
        
        averages = {}
        for weekday in range(7):
            averages[weekday] = float(weekday_avg.get(weekday, 0.0))
        
        return averages
    
    def _calculate_weekday_volatility(self, df: pd.DataFrame) -> Dict[int, float]:
        """Calculate standard deviation per weekday."""
        if df.empty:
            return {i: 0.0 for i in range(7)}
        
        weekday_std = df.groupby('weekday')['quantity'].std()
        
        volatility = {}
        for weekday in range(7):
            volatility[weekday] = float(weekday_std.get(weekday, 0.0))
        
        return volatility
    
    def _calculate_weekend_boost(self, df: pd.DataFrame) -> float:
        """Calculate weekend vs weekday multiplier."""
        if df.empty:
            return 1.0
        
        weekend_avg = df[df['is_weekend']]['quantity'].mean()
        weekday_avg = df[~df['is_weekend']]['quantity'].mean()
        
        if weekday_avg == 0:
            return 1.0
        
        return float(weekend_avg / weekday_avg)
    
    def _calculate_trend(self, df: pd.DataFrame) -> float:
        """Calculate long-term trend component."""
        if df.empty or len(df) < 30:
            return 0.0
        
        # Simple linear regression
        df_sorted = df.sort_values('full_date')
        x = range(len(df_sorted))
        y = df_sorted['quantity'].values
        
        n = len(x)
        sum_x = sum(x)
        sum_y = sum(y)
        sum_xy = sum(x[i] * y[i] for i in range(n))
        sum_x2 = sum(x[i] ** 2 for i in range(n))
        
        slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x ** 2) if (n * sum_x2 - sum_x ** 2) != 0 else 0
        
        return float(slope)
    
    def _calculate_seasonal_component(self, df: pd.DataFrame) -> float:
        """Calculate seasonal pattern component."""
        if df.empty:
            return 0.0
        
        monthly_seasonality = self._calculate_monthly_seasonality(df)
        current_month = date.today().month
        
        return float(monthly_seasonality.get(current_month, 1.0))
    
    def _calculate_residual(self, df: pd.DataFrame) -> float:
        """Calculate residual (unexplained variance)."""
        if df.empty:
            return 0.0
        
        # Simplified: variance not explained by trend and seasonality
        variance = df['quantity'].var()
        return float(variance) if not pd.isna(variance) else 0.0
    
    def _calculate_decomposition_quality(self, df: pd.DataFrame) -> float:
        """Calculate R² of decomposition."""
        if df.empty or len(df) < 30:
            return 0.0
        
        # Simplified R² calculation
        y = df['quantity'].values
        y_mean = y.mean()
        
        ss_res = sum((y - y_mean) ** 2)
        ss_tot = sum((y - y_mean) ** 2)
        
        r2 = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0.0
        return float(max(0.0, min(1.0, r2)))
    
    def _calculate_lag_average(self, df: pd.DataFrame, days: int) -> float:
        """Calculate lag average (last N days)."""
        if df.empty:
            return 0.0
        
        df_sorted = df.sort_values('full_date', ascending=False)
        recent = df_sorted.head(days)
        
        return float(recent['quantity'].mean()) if not recent.empty else 0.0
    
    def _calculate_rolling_mean(self, df: pd.DataFrame, window: int) -> float:
        """Calculate rolling mean."""
        if df.empty:
            return 0.0
        
        df_sorted = df.sort_values('full_date', ascending=False)
        rolling = df_sorted['quantity'].rolling(window=min(window, len(df_sorted)), min_periods=1).mean()
        
        return float(rolling.iloc[0]) if not rolling.empty else 0.0
    
    def _calculate_rolling_std(self, df: pd.DataFrame, window: int) -> float:
        """Calculate rolling standard deviation."""
        if df.empty:
            return 0.0
        
        df_sorted = df.sort_values('full_date', ascending=False)
        rolling = df_sorted['quantity'].rolling(window=min(window, len(df_sorted)), min_periods=1).std()
        
        return float(rolling.iloc[0]) if not pd.isna(rolling.iloc[0]) else 0.0
    
    def _calculate_holiday_impact(self, df: pd.DataFrame) -> float:
        """Calculate holiday impact multiplier."""
        if df.empty:
            return 1.0
        
        holiday_avg = df[df['is_holiday']]['quantity'].mean()
        non_holiday_avg = df[~df['is_holiday']]['quantity'].mean()
        
        if non_holiday_avg == 0:
            return 1.0
        
        return float(holiday_avg / non_holiday_avg) if not pd.isna(holiday_avg) else 1.0
    
    def _calculate_carnaval_impact(self, df: pd.DataFrame) -> float:
        """Calculate Carnaval impact multiplier."""
        if df.empty:
            return 1.0
        
        carnaval_avg = df[df['is_carnaval']]['quantity'].mean()
        non_carnaval_avg = df[~df['is_carnaval']]['quantity'].mean()
        
        if non_carnaval_avg == 0:
            return 1.0
        
        return float(carnaval_avg / non_carnaval_avg) if not pd.isna(carnaval_avg) else 1.0
    
    def _calculate_natal_impact(self, df: pd.DataFrame) -> float:
        """Calculate Natal impact multiplier."""
        if df.empty:
            return 1.0
        
        natal_avg = df[df['is_natal']]['quantity'].mean()
        non_natal_avg = df[~df['is_natal']]['quantity'].mean()
        
        if non_natal_avg == 0:
            return 1.0
        
        return float(natal_avg / non_natal_avg) if not pd.isna(natal_avg) else 1.0
    
    def _generate_default_features(self, analysis_date: date) -> Dict:
        """Generate default features when no historical data."""
        return {
            'item_id': None,
            'site_id': None,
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
        with self.db.get_session() as session:
            session.execute(
                """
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
                """,
                features
            )
            session.commit()
```

**Checklist:**
- [ ] Create service file
- [ ] Install pandas: `pip install pandas`
- [ ] Test feature calculation with sample data
- [ ] Verify database inserts
- [ ] Test with empty data (default features)

---

## 🔌 Phase 2: Backend API Enhancement

### Step 2.1: Enhance Temporal Features Endpoint

**Priority**: HIGH  
**Estimated Time**: 3-4 hours

```python
# File: backend/app/api/v1/routes/temporal_features.py
# Enhancement: Add new endpoint for temporal summary

from fastapi import APIRouter, Query, Depends
from typing import Optional
from datetime import date
from backend.services.database_service import db_service
from backend.services.temporal_feature_calculator import TemporalFeatureCalculator
from backend.app.api.v1.schemas.features import (
    FeatureCategoryResponse,
    CalendarFeatures,
    FeatureMetadata
)
import json

router = APIRouter(prefix="/features/temporal", tags=["temporal"])

# ... existing endpoints ...

@router.get("/summary", response_model=dict)
async def get_temporal_summary(
    item_id: Optional[int] = Query(None),
    site_id: Optional[int] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None)
):
    """
    Get comprehensive temporal features summary.
    
    Returns:
        - Events (Brazilian calendar)
        - Seasonality matrix
        - Cyclical encoding samples
        - Forecast slices
        - Summary statistics
    """
    try:
        # Set default date range
        if not start_date:
            start_date = date.today() - timedelta(days=30)
        if not end_date:
            end_date = date.today() + timedelta(days=30)
        
        # 1. Get Brazilian calendar events
        events = await get_brazilian_calendar_events(start_date, end_date)
        
        # 2. Get temporal features analysis
        temporal_analysis = await get_temporal_analysis(item_id, site_id, start_date, end_date)
        
        # 3. Build seasonality matrix
        seasonality_matrix = build_seasonality_matrix(temporal_analysis)
        
        # 4. Get cyclical encoding samples
        cyclical_samples = get_cyclical_samples(temporal_analysis)
        
        # 5. Get forecast slices (if available)
        forecast_slices = await get_forecast_slices(item_id, site_id, start_date, end_date)
        
        # 6. Build summary
        summary = build_temporal_summary(events, temporal_analysis)
        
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
                'generated_at': datetime.utcnow().isoformat()
            }
        }
    
    except Exception as e:
        logger.error(f"Error getting temporal summary: {e}")
        # Fallback to mock data
        return generate_mock_temporal_summary(start_date, end_date)

async def get_brazilian_calendar_events(start_date: date, end_date: date) -> List[Dict]:
    """Get Brazilian calendar events for date range."""
    with db_service.get_session() as session:
        result = session.execute(
            """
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
            """,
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

async def get_temporal_analysis(
    item_id: Optional[int],
    site_id: Optional[int],
    start_date: date,
    end_date: date
) -> List[Dict]:
    """Get temporal features analysis."""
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
        result = session.execute(query, params)
        row = result.fetchone()
    
    if not row:
        return None
    
    return {
        'seasonality_factor_monthly': row.seasonality_factor_monthly,
        'seasonality_factor_weekly': row.seasonality_factor_weekly,
        'seasonality_strength': float(row.seasonality_strength) if row.seasonality_strength else 0.0,
        'weekday_avg_demand': row.weekday_avg_demand,
        'weekday_volatility': row.weekday_volatility,
        'weekend_boost_factor': float(row.weekend_boost_factor) if row.weekend_boost_factor else 1.0
    }

def build_seasonality_matrix(temporal_analysis: Optional[Dict]) -> List[List[float]]:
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

def get_cyclical_samples(temporal_analysis: Optional[Dict]) -> List[Dict]:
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

async def get_forecast_slices(
    item_id: Optional[int],
    site_id: Optional[int],
    start_date: date,
    end_date: date
) -> List[Dict]:
    """Get forecast slices for comparison."""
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
        result = session.execute(query, params)
        rows = result.fetchall()
    
    slices = []
    for row in rows:
        slices.append({
            'date': row.full_date.isoformat(),
            'actual': float(row.actual) if row.actual else None,
            'predicted': float(row.predicted) if row.predicted else None
        })
    
    return slices

def build_temporal_summary(events: List[Dict], temporal_analysis: Optional[Dict]) -> Dict:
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
```

**Checklist:**
- [ ] Add new `/summary` endpoint
- [ ] Test endpoint with database data
- [ ] Test endpoint with empty database (fallback)
- [ ] Verify response structure matches frontend expectations
- [ ] Add error handling

---

## 🎨 Phase 3: Frontend Component Integration

### Step 3.1: Update Frontend to Use New Summary Endpoint

**Priority**: HIGH  
**Estimated Time**: 2-3 hours

```typescript
// File: frontend/src/lib/api.ts
// Add new method

async getTemporalSummary(
  itemId?: number,
  siteId?: number,
  startDate?: string,
  endDate?: string
): Promise<TemporalSummaryResponse> {
  const params = new URLSearchParams();
  if (itemId) params.append('item_id', itemId.toString());
  if (siteId) params.append('site_id', siteId.toString());
  if (startDate) params.append('start_date', startDate);
  if (endDate) params.append('end_date', endDate);
  
  return this.fetch<TemporalSummaryResponse>(
    `/api/v1/features/temporal/summary?${params.toString()}`
  );
}
```

```typescript
// File: frontend/src/app/features/temporal/page.tsx
// Update fetchTemporalData function

const fetchTemporalData = async () => {
  setLoading(true);
  try {
    // Use new summary endpoint (single call instead of 3 separate calls)
    const summaryData = await apiClient.getTemporalSummary(
      undefined, // itemId
      undefined, // siteId
      startDate,
      endDate
    );
    
    // Transform data
    setEvents(summaryData.events || []);
    setSeasonalityMatrix(summaryData.seasonality_matrix || []);
    setCyclicalSamples(summaryData.cyclical_samples || []);
    setForecastSlices(summaryData.forecast_slices || []);
    setSummary(summaryData.summary || null);
    
  } catch (error: any) {
    console.warn('Failed to fetch temporal summary, using mock data:', error.message);
    initializeMockData();
  } finally {
    setLoading(false);
  }
};
```

**Checklist:**
- [ ] Add `getTemporalSummary` to API client
- [ ] Update `fetchTemporalData` to use summary endpoint
- [ ] Test with backend running
- [ ] Test with backend offline (fallback)
- [ ] Verify all components render correctly

---

## 📊 Phase 4: Sub-tab Progressive Activation

### Step 4.1: Activate Hero Summary Sub-tab

**Priority**: HIGH  
**Estimated Time**: 1-2 hours

**Status**: ✅ Already implemented in `page.tsx`

**Enhancement**: Connect to real database summary

```typescript
// File: frontend/src/app/features/temporal/page.tsx
// Hero Summary already exists, just ensure it uses real data

{summary && (
  <Card className="glass-card-glow animate-fade-in-up">
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      {/* Next Event Card */}
      <div className="bg-brand-cyan/10 rounded-xl p-4 border border-brand-cyan/30">
        <div className="text-xs text-brand-slate mb-1">Próximo Evento</div>
        <div className="text-lg font-semibold text-brand-lightest-slate">
          {summary.nextEvent?.label || 'Nenhum evento próximo'}
        </div>
        {summary.nextEvent && (
          <div className="text-xs text-brand-slate mt-1">
            {new Date(summary.nextEvent.date).toLocaleDateString('pt-BR')}
          </div>
        )}
      </div>
      
      {/* Confidence Card */}
      <div className="bg-brand-cyan/10 rounded-xl p-4 border border-brand-cyan/30">
        <div className="text-xs text-brand-slate mb-1">Confiança</div>
        <div className="text-lg font-semibold text-brand-lightest-slate">
          {(summary.confidence * 100).toFixed(0)}%
        </div>
        <div className="text-xs text-brand-slate mt-1">
          Baseado em força sazonal
        </div>
      </div>
      
      {/* Risk Level Card */}
      <div className="bg-brand-cyan/10 rounded-xl p-4 border border-brand-cyan/30">
        <div className="text-xs text-brand-slate mb-1">Nível de Risco</div>
        <div className={`text-lg font-semibold ${
          summary.riskLevel === 'high' ? 'text-red-400' :
          summary.riskLevel === 'medium' ? 'text-yellow-400' :
          'text-green-400'
        }`}>
          {summary.riskLevel === 'high' ? 'Alto' :
           summary.riskLevel === 'medium' ? 'Médio' : 'Baixo'}
        </div>
      </div>
    </div>
  </Card>
)}
```

**Checklist:**
- [ ] Verify Hero Summary renders with real data
- [ ] Test with empty summary (fallback)
- [ ] Verify date formatting
- [ ] Test risk level colors

---

### Step 4.2: Activate Event Timeline Sub-tab

**Priority**: HIGH  
**Estimated Time**: 2-3 hours

**Status**: ✅ Already implemented, needs database connection

**Enhancement**: Use real calendar events from database

```typescript
// File: frontend/src/app/features/temporal/page.tsx
// Event Timeline already exists, ensure it uses events from API

{/* Event Timeline */}
<Card className="glass-card-glow animate-fade-in-up" style={{ animationDelay: '0.2s' }}>
  <div className="flex items-center gap-3 mb-4 pb-4 border-b border-brand-light-navy/50">
    <div className="w-8 h-8 bg-brand-cyan/10 rounded-lg flex items-center justify-center text-xl">
      📅
    </div>
    <div>
      <h3 className="text-lg font-semibold text-brand-lightest-slate">Cronograma de Eventos</h3>
      <p className="text-xs text-brand-slate">Eventos brasileiros e sazonais que impactam demanda</p>
    </div>
  </div>
  
  {/* Timeline visualization */}
  <div className="relative">
    {filteredEvents.map((event, idx) => (
      <TimelineEvent
        key={event.id}
        event={event}
        isSelected={selectedTimelineItem === idx}
        onClick={() => setSelectedTimelineItem(idx)}
      />
    ))}
  </div>
</Card>
```

**Database Query**: Events come from `analytics.dim_brazilian_calendar` via `/summary` endpoint

**Checklist:**
- [ ] Verify events render from database
- [ ] Test timeline interaction
- [ ] Verify event details tooltip
- [ ] Test date range filtering

---

### Step 4.3: Activate Seasonality Heatmap Sub-tab

**Priority**: MEDIUM  
**Estimated Time**: 3-4 hours

**Status**: ✅ Component exists, needs database data

**Enhancement**: Use real seasonality matrix from temporal analysis

```typescript
// File: frontend/src/app/features/temporal/page.tsx
// Seasonality Heatmap already exists

<SeasonalityHeatmap matrix={seasonalityMatrix} />
```

**Database Source**: `analytics.temporal_features_analysis.seasonality_factor_monthly` × `seasonality_factor_weekly`

**Checklist:**
- [ ] Verify heatmap renders with real data
- [ ] Test hover tooltips
- [ ] Verify color scaling
- [ ] Test with empty matrix (fallback)

---

### Step 4.4: Activate Cyclical Encoding Sub-tab

**Priority**: MEDIUM  
**Estimated Time**: 2-3 hours

**Status**: ✅ Component exists, needs real calculation

**Enhancement**: Calculate cyclical encoding from temporal features

```typescript
// File: frontend/src/app/features/temporal/page.tsx
// Cyclical Encoding already exists

<Card className="glass-card-glow animate-fade-in-up" style={{ animationDelay: '0.4s' }}>
  <CyclicalExplanation />
  <ResponsiveContainer width="100%" height={300}>
    <LineChart data={cyclicalSamples}>
      <XAxis dataKey="label" />
      <YAxis />
      <Tooltip />
      <Legend />
      <Line type="monotone" dataKey="sin" stroke="#20A084" name="Sin" />
      <Line type="monotone" dataKey="cos" stroke="#3b82f6" name="Cos" />
    </LineChart>
  </ResponsiveContainer>
</Card>
```

**Database Source**: Calculated on-the-fly from date features (no database storage needed)

**Checklist:**
- [ ] Verify cyclical samples calculated correctly
- [ ] Test chart rendering
- [ ] Verify explanation text
- [ ] Test with different date ranges

---

### Step 4.5: Activate Forecast Comparison Sub-tab

**Priority**: MEDIUM  
**Estimated Time**: 3-4 hours

**Status**: ✅ Component exists, needs ML forecast integration

**Enhancement**: Connect to `analytics.forecasts` table

```typescript
// File: frontend/src/app/features/temporal/page.tsx
// Forecast Comparison already exists

<ComposedChart data={forecastSlices}>
  <Area
    type="monotone"
    dataKey="predicted"
    fill="#20A084"
    fillOpacity={0.3}
    name="Previsto"
  />
  <Line
    type="monotone"
    dataKey="actual"
    stroke="#3b82f6"
    strokeWidth={2}
    name="Realizado"
  />
</ComposedChart>
```

**Database Source**: `analytics.forecasts` joined with `core.fact_demand_daily`

**Checklist:**
- [ ] Verify forecast slices from database
- [ ] Test chart with real vs predicted
- [ ] Calculate and display MAPE
- [ ] Test with missing forecast data

---

### Step 4.6: Activate Action Playbook Sub-tab

**Priority**: MEDIUM  
**Estimated Time**: 2-3 hours

**Status**: ✅ Component exists, needs recommendation integration

**Enhancement**: Connect to `analytics.prescriptive_recommendations`

```typescript
// File: frontend/src/app/features/temporal/page.tsx
// Action Playbook already exists

{filteredEvents.map((event, idx) => (
  <ActionCard key={event.id} event={event} delay={idx * 0.1} />
))}
```

**Database Source**: `analytics.dim_brazilian_calendar.recommended_actions` + `analytics.prescriptive_recommendations`

**Checklist:**
- [ ] Verify actions from database
- [ ] Test action card rendering
- [ ] Verify action categorization
- [ ] Test with empty actions (fallback)

---

## 🧪 Phase 5: Testing & Validation

### Step 5.1: Unit Tests

**Priority**: HIGH  
**Estimated Time**: 4-5 hours

```python
# File: backend/tests/test_temporal_features.py

import pytest
from datetime import date, timedelta
from backend.services.temporal_feature_calculator import TemporalFeatureCalculator
from backend.app.api.v1.routes.temporal_features import get_temporal_summary

def test_calculate_monthly_seasonality():
    """Test monthly seasonality calculation."""
    calculator = TemporalFeatureCalculator()
    # ... test implementation

def test_get_brazilian_calendar_events():
    """Test calendar events retrieval."""
    # ... test implementation

def test_build_seasonality_matrix():
    """Test seasonality matrix building."""
    # ... test implementation
```

**Checklist:**
- [ ] Write unit tests for feature calculator
- [ ] Write unit tests for API endpoints
- [ ] Write unit tests for data transformation
- [ ] Achieve >80% code coverage

---

### Step 5.2: Integration Tests

**Priority**: HIGH  
**Estimated Time**: 3-4 hours

```python
# File: backend/tests/test_temporal_integration.py

def test_temporal_summary_endpoint_with_database():
    """Test summary endpoint with real database."""
    # ... test implementation

def test_temporal_summary_endpoint_fallback():
    """Test summary endpoint fallback to mock data."""
    # ... test implementation
```

**Checklist:**
- [ ] Write integration tests
- [ ] Test with populated database
- [ ] Test with empty database
- [ ] Test error scenarios

---

### Step 5.3: E2E Tests

**Priority**: MEDIUM  
**Estimated Time**: 4-5 hours

```typescript
// File: frontend/__tests__/e2e/temporal-features.test.ts

import { test, expect } from '@playwright/test';

test('temporal features page loads', async ({ page }) => {
  await page.goto('/features/temporal');
  await expect(page.locator('h1')).toContainText('Features Temporais');
});

test('event timeline displays events', async ({ page }) => {
  await page.goto('/features/temporal');
  await expect(page.locator('[data-testid="event-timeline"]')).toBeVisible();
});
```

**Checklist:**
- [ ] Write E2E tests for page load
- [ ] Write E2E tests for interactions
- [ ] Write E2E tests for data fetching
- [ ] Test error scenarios

---

## 📈 Phase 6: Performance Optimization

### Step 6.1: Database Query Optimization

**Priority**: MEDIUM  
**Estimated Time**: 2-3 hours

**Actions:**
- [ ] Add composite indexes for common queries
- [ ] Implement query result caching (Redis)
- [ ] Add materialized views for aggregations
- [ ] Optimize JSONB queries

### Step 6.2: API Response Optimization

**Priority**: MEDIUM  
**Estimated Time**: 2-3 hours

**Actions:**
- [ ] Add response compression
- [ ] Implement pagination for large datasets
- [ ] Add ETag headers for caching
- [ ] Optimize JSON serialization

### Step 6.3: Frontend Optimization

**Priority**: LOW  
**Estimated Time**: 2-3 hours

**Actions:**
- [ ] Implement virtual scrolling for event list
- [ ] Lazy load charts
- [ ] Memoize expensive calculations
- [ ] Code splitting for temporal page

---

## ✅ Complete Implementation Checklist

### Phase 1: Database Foundation
- [ ] Create `core.dim_calendar` table
- [ ] Create `analytics.temporal_features_analysis` table
- [ ] Create `analytics.dim_brazilian_calendar` table
- [ ] Populate calendar dimension (2020-2030)
- [ ] Populate Brazilian calendar events (2024-2026)
- [ ] Create temporal feature calculator service
- [ ] Test feature calculation

### Phase 2: Backend API Enhancement
- [ ] Add `/api/v1/features/temporal/summary` endpoint
- [ ] Implement `get_brazilian_calendar_events()`
- [ ] Implement `get_temporal_analysis()`
- [ ] Implement `build_seasonality_matrix()`
- [ ] Implement `get_cyclical_samples()`
- [ ] Implement `get_forecast_slices()`
- [ ] Implement `build_temporal_summary()`
- [ ] Add error handling and fallbacks

### Phase 3: Frontend Integration
- [ ] Add `getTemporalSummary()` to API client
- [ ] Update `fetchTemporalData()` to use summary endpoint
- [ ] Test with backend running
- [ ] Test with backend offline

### Phase 4: Sub-tab Activation
- [ ] ✅ Hero Summary (already active)
- [ ] Activate Event Timeline with database
- [ ] Activate Seasonality Heatmap with database
- [ ] Activate Cyclical Encoding with real calculation
- [ ] Activate Forecast Comparison with ML data
- [ ] Activate Action Playbook with recommendations

### Phase 5: Testing
- [ ] Unit tests for feature calculator
- [ ] Unit tests for API endpoints
- [ ] Integration tests
- [ ] E2E tests
- [ ] Performance tests

### Phase 6: Optimization
- [ ] Database query optimization
- [ ] API response optimization
- [ ] Frontend optimization
- [ ] Caching implementation

---

## 🎯 Success Criteria

### Functional Requirements
- ✅ All 6 sub-tabs render correctly
- ✅ Data loads from database when available
- ✅ Graceful fallback to mock data when database empty
- ✅ All interactions work (timeline, filters, date range)
- ✅ Charts render with real data

### Performance Requirements
- ✅ API response time < 200ms (p95)
- ✅ Page load time < 2s
- ✅ Chart render time < 500ms
- ✅ Database queries < 100ms (p95)

### Quality Requirements
- ✅ >80% code coverage
- ✅ No console errors
- ✅ Responsive design works
- ✅ Accessibility (ARIA labels)

---

## 📚 Related Documents

- **Database Design**: `DATABASE_DESIGN_SPEC.md` (Table 16)
- **Integration Report**: `FULLSTACK_INTEGRATION_REPORT.md`
- **Feature Specs**: `specs_features_temporal.md`
- **Breakdown**: `features_temporal_breakdown.md`
- **HTML Prototype**: `index.html`

---

## 🚀 Next Steps After Temporal Features

Once temporal features are fully integrated, use this same scaffold pattern for:

1. **Climate Features** → `features/climate/FULLSTACK_INTEGRATION_SCAFFOLD.md`
2. **Economic Features** → `features/economic/FULLSTACK_INTEGRATION_SCAFFOLD.md`
3. **5G Features** → `features/5g/FULLSTACK_INTEGRATION_SCAFFOLD.md`
4. ... (all 9 feature tabs)

Each will follow the same 6-phase approach, progressively activating one feature at a time.

---

**Last Updated:** 2025-11-18  
**Version:** 1.0.0  
**Status:** 📋 Ready for Implementation

