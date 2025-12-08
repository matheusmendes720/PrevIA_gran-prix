# 🛠️ Temporal Features - Implementation Scripts
## Ready-to-Run Scripts for Database Setup & Data Seeding

**Version:** 1.0.0  
**Date:** 2025-11-18  
**Purpose:** Executable scripts for Phase 1 implementation

---

## 📋 Quick Start

### Prerequisites
```bash
# Install required packages
pip install pandas holidays python-dateutil
```

### Execution Order
1. Run migrations (creates tables)
2. Seed calendar dimension
3. Seed Brazilian calendar events
4. Calculate temporal features (optional, requires demand data)

---

## 🗄️ Migration Scripts

### Script 1: Create Calendar Dimension

**File:** `backend/data/migrations/001_create_calendar_dimension.sql`

```sql
-- Calendar Dimension Migration
-- Run this first before any other temporal feature migrations

BEGIN;

-- Create schema if not exists
CREATE SCHEMA IF NOT EXISTS core;
CREATE SCHEMA IF NOT EXISTS analytics;

-- Calendar Dimension
CREATE TABLE IF NOT EXISTS core.dim_calendar (
  date_id SERIAL PRIMARY KEY,
  full_date DATE UNIQUE NOT NULL,
  year SMALLINT NOT NULL,
  month SMALLINT NOT NULL CHECK (month BETWEEN 1 AND 12),
  quarter SMALLINT NOT NULL CHECK (quarter BETWEEN 1 AND 4),
  weekday SMALLINT NOT NULL CHECK (weekday BETWEEN 0 AND 6),
  day_of_month SMALLINT NOT NULL CHECK (day_of_month BETWEEN 1 AND 31),
  week_of_year SMALLINT NOT NULL CHECK (week_of_year BETWEEN 1 AND 53),
  day_of_year SMALLINT NOT NULL CHECK (day_of_year BETWEEN 1 AND 366),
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

-- Indexes
CREATE INDEX IF NOT EXISTS ix_dim_calendar_date ON core.dim_calendar(full_date);
CREATE INDEX IF NOT EXISTS ix_dim_calendar_year_month ON core.dim_calendar(year, month);
CREATE INDEX IF NOT EXISTS ix_dim_calendar_weekday ON core.dim_calendar(weekday) WHERE is_weekend = false;
CREATE INDEX IF NOT EXISTS ix_dim_calendar_holiday ON core.dim_calendar(is_holiday) WHERE is_holiday = true;
CREATE INDEX IF NOT EXISTS ix_dim_calendar_carnaval ON core.dim_calendar(is_carnaval) WHERE is_carnaval = true;

COMMIT;
```

**Run Command:**
```bash
psql -U nova_corrente -d nova_corrente -f backend/data/migrations/001_create_calendar_dimension.sql
```

---

### Script 2: Create Temporal Features Analysis Table

**File:** `backend/data/migrations/002_create_temporal_features_analysis.sql`

```sql
-- Temporal Features Analysis Migration
-- Requires: core.dim_calendar, core.dim_item, core.dim_site

BEGIN;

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
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  UNIQUE (item_id, site_id, analysis_date)
);

-- Indexes
CREATE INDEX IF NOT EXISTS ix_temporal_item_site_date ON analytics.temporal_features_analysis(item_id, site_id, analysis_date);
CREATE INDEX IF NOT EXISTS ix_temporal_analysis_date ON analytics.temporal_features_analysis(analysis_date DESC);
CREATE INDEX IF NOT EXISTS gin_temporal_seasonality_monthly ON analytics.temporal_features_analysis USING GIN (seasonality_factor_monthly);
CREATE INDEX IF NOT EXISTS gin_temporal_seasonality_weekly ON analytics.temporal_features_analysis USING GIN (seasonality_factor_weekly);
CREATE INDEX IF NOT EXISTS gin_temporal_weekday_avg ON analytics.temporal_features_analysis USING GIN (weekday_avg_demand);

COMMIT;
```

**Run Command:**
```bash
psql -U nova_corrente -d nova_corrente -f backend/data/migrations/002_create_temporal_features_analysis.sql
```

---

### Script 3: Create Brazilian Calendar Table

**File:** `backend/data/migrations/003_create_brazilian_calendar.sql`

```sql
-- Brazilian Calendar Migration
-- Requires: core.dim_calendar

BEGIN;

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
  feriado TEXT,
  event_name TEXT,
  descricao TEXT,
  tipo_feriado TEXT CHECK (tipo_feriado IN ('NACIONAL', 'REGIONAL', 'MUNICIPAL', NULL)),
  
  -- Impact Metrics
  impact_demanda DECIMAL(5,4) DEFAULT 1.0,
  demand_delta_percent NUMERIC(5,2),
  
  -- Narrative
  narrative TEXT,
  recommended_actions TEXT[],
  
  -- Metadata
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  UNIQUE (full_date)
);

-- Indexes
CREATE INDEX IF NOT EXISTS ix_brazilian_calendar_date ON analytics.dim_brazilian_calendar(full_date);
CREATE INDEX IF NOT EXISTS ix_brazilian_calendar_feriado ON analytics.dim_brazilian_calendar(is_feriado) WHERE is_feriado = true;
CREATE INDEX IF NOT EXISTS ix_brazilian_calendar_carnaval ON analytics.dim_brazilian_calendar(is_carnaval) WHERE is_carnaval = true;
CREATE INDEX IF NOT EXISTS ix_brazilian_calendar_chuva ON analytics.dim_brazilian_calendar(is_chuva_sazonal) WHERE is_chuva_sazonal = true;
CREATE INDEX IF NOT EXISTS gin_brazilian_calendar_actions ON analytics.dim_brazilian_calendar USING GIN (recommended_actions);

COMMIT;
```

**Run Command:**
```bash
psql -U nova_corrente -d nova_corrente -f backend/data/migrations/003_create_brazilian_calendar.sql
```

---

## 🌱 Seed Scripts

### Script 4: Populate Calendar Dimension

**File:** `backend/scripts/seed_calendar_dimension.py`

```python
#!/usr/bin/env python3
"""
Seed Calendar Dimension with dates from 2020 to 2030.
Includes Brazilian holidays and seasonal indicators.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import date, timedelta
from backend.services.database_service import db_service
import holidays
from sqlalchemy import text

def calculate_easter(year: int) -> date:
    """Calculate Easter date using algorithm."""
    # Algorithm from: https://en.wikipedia.org/wiki/Computus
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return date(year, month, day)

def is_carnaval_period(d: date) -> bool:
    """Check if date is during Carnaval period."""
    easter = calculate_easter(d.year)
    carnaval_start = easter - timedelta(days=47)
    carnaval_end = easter - timedelta(days=40)
    return carnaval_start <= d <= carnaval_end

def calculate_seasonality_factor(month: int, weekday: int) -> float:
    """Calculate seasonality factor."""
    # Higher demand in summer months (Dec-Feb), lower on weekends
    month_factor = 1.0 + 0.1 * abs(month - 1) / 6 if month in [12, 1, 2] else 0.95
    weekday_factor = 0.9 if weekday >= 5 else 1.0
    return round(month_factor * weekday_factor, 4)

def calculate_demand_multiplier(is_holiday, is_carnaval, is_verao, is_chuva) -> float:
    """Calculate demand multiplier."""
    multiplier = 1.0
    if is_carnaval:
        multiplier *= 0.7
    elif is_holiday:
        multiplier *= 0.8
    if is_verao:
        multiplier *= 1.1
    if is_chuva:
        multiplier *= 1.2
    return round(multiplier, 4)

def populate_calendar_dimension(start_year=2020, end_year=2030):
    """Populate calendar dimension."""
    print(f"🌱 Seeding calendar dimension: {start_year} to {end_year}...")
    
    br_holidays = holidays.Brazil(years=range(start_year, end_year + 1))
    
    current_date = date(start_year, 1, 1)
    end_date = date(end_year, 12, 31)
    
    batch_size = 1000
    batch = []
    total_inserted = 0
    
    with db_service.get_session() as session:
        while current_date <= end_date:
            # Calculate attributes
            year = current_date.year
            month = current_date.month
            quarter = (month - 1) // 3 + 1
            weekday = current_date.weekday()
            day_of_month = current_date.day
            week_of_year = current_date.isocalendar()[1]
            day_of_year = current_date.timetuple().tm_yday
            
            # Holiday checks
            is_holiday = current_date in br_holidays
            holiday_name = br_holidays.get(current_date)
            holiday_type = 'NACIONAL' if is_holiday else None
            
            # Brazilian-specific
            is_carnaval = is_carnaval_period(current_date)
            is_natal = month == 12 and day_of_month >= 20
            is_verao = month in [12, 1, 2]
            is_chuva_sazonal = month in [5, 6, 7, 8]
            
            # Factors
            seasonality_factor = calculate_seasonality_factor(month, weekday)
            demand_multiplier = calculate_demand_multiplier(
                is_holiday, is_carnaval, is_verao, is_chuva_sazonal
            )
            
            batch.append({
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
                'holiday_type': holiday_type,
                'is_carnaval': is_carnaval,
                'is_natal': is_natal,
                'is_verao': is_verao,
                'is_chuva_sazonal': is_chuva_sazonal,
                'fiscal_year': year,
                'fiscal_quarter': quarter,
                'seasonality_factor': seasonality_factor,
                'demand_multiplier': demand_multiplier
            })
            
            # Batch insert
            if len(batch) >= batch_size:
                session.execute(
                    text("""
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
                    """),
                    batch
                )
                session.commit()
                total_inserted += len(batch)
                print(f"  ✅ Inserted {total_inserted} dates...")
                batch = []
            
            current_date += timedelta(days=1)
        
        # Insert remaining
        if batch:
            session.execute(
                text("""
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
                """),
                batch
            )
            session.commit()
            total_inserted += len(batch)
    
    print(f"✅ Calendar dimension populated: {total_inserted} dates")
    return total_inserted

if __name__ == '__main__':
    try:
        populate_calendar_dimension(2020, 2030)
        print("✅ Calendar dimension seeding complete!")
    except Exception as e:
        print(f"❌ Error seeding calendar dimension: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
```

**Run Command:**
```bash
cd backend
python scripts/seed_calendar_dimension.py
```

---

### Script 5: Populate Brazilian Calendar Events

**File:** `backend/scripts/seed_brazilian_calendar.py`

```python
#!/usr/bin/env python3
"""
Seed Brazilian Calendar with events, narratives, and recommended actions.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import date, timedelta
from backend.services.database_service import db_service
from sqlalchemy import text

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
    if cal.is_holiday:
        actions.append("Ajustar cronograma de entregas para evitar atrasos")
    return actions

def populate_brazilian_calendar(start_year=2024, end_year=2026):
    """Populate Brazilian calendar."""
    print(f"🌱 Seeding Brazilian calendar: {start_year} to {end_year}...")
    
    current_date = date(start_year, 1, 1)
    end_date = date(end_year, 12, 31)
    
    batch_size = 1000
    batch = []
    total_inserted = 0
    
    with db_service.get_session() as session:
        while current_date <= end_date:
            # Get calendar data
            result = session.execute(
                text("SELECT * FROM core.dim_calendar WHERE full_date = :date"),
                {'date': current_date}
            )
            cal = result.fetchone()
            
            if not cal:
                current_date += timedelta(days=1)
                continue
            
            # Only process significant events
            if not (cal.is_holiday or cal.is_carnaval or cal.is_chuva_sazonal or cal.is_verao):
                current_date += timedelta(days=1)
                continue
            
            # Create event record
            event_name = get_seasonal_event_name(cal) or cal.holiday_name
            narrative = generate_narrative(cal)
            actions = generate_recommended_actions(cal)
            
            batch.append({
                'full_date': current_date,
                'is_feriado': cal.is_holiday,
                'is_carnaval': cal.is_carnaval,
                'is_natal': cal.is_natal,
                'is_verao': cal.is_verao,
                'is_chuva_sazonal': cal.is_chuva_sazonal,
                'nome_feriado': cal.holiday_name,
                'feriado': cal.holiday_name,
                'event_name': event_name,
                'descricao': get_event_description(cal),
                'tipo_feriado': cal.holiday_type,
                'impact_demanda': cal.demand_multiplier,
                'demand_delta_percent': (cal.demand_multiplier - 1.0) * 100,
                'narrative': narrative,
                'recommended_actions': actions
            })
            
            # Batch insert
            if len(batch) >= batch_size:
                session.execute(
                    text("""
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
                    """),
                    batch
                )
                session.commit()
                total_inserted += len(batch)
                print(f"  ✅ Inserted {total_inserted} events...")
                batch = []
            
            current_date += timedelta(days=1)
        
        # Insert remaining
        if batch:
            session.execute(
                text("""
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
                """),
                batch
            )
            session.commit()
            total_inserted += len(batch)
    
    print(f"✅ Brazilian calendar populated: {total_inserted} events")
    return total_inserted

if __name__ == '__main__':
    try:
        populate_brazilian_calendar(2024, 2026)
        print("✅ Brazilian calendar seeding complete!")
    except Exception as e:
        print(f"❌ Error seeding Brazilian calendar: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
```

**Run Command:**
```bash
cd backend
python scripts/seed_brazilian_calendar.py
```

---

## 🔄 Quick Setup Script

**File:** `backend/scripts/setup_temporal_features.sh`

```bash
#!/bin/bash
# Quick setup script for temporal features database

set -e

echo "🚀 Setting up Temporal Features Database..."

# Step 1: Run migrations
echo "📦 Step 1: Running migrations..."
psql -U nova_corrente -d nova_corrente -f backend/data/migrations/001_create_calendar_dimension.sql
psql -U nova_corrente -d nova_corrente -f backend/data/migrations/002_create_temporal_features_analysis.sql
psql -U nova_corrente -d nova_corrente -f backend/data/migrations/003_create_brazilian_calendar.sql

# Step 2: Seed calendar dimension
echo "🌱 Step 2: Seeding calendar dimension..."
python backend/scripts/seed_calendar_dimension.py

# Step 3: Seed Brazilian calendar
echo "🌱 Step 3: Seeding Brazilian calendar..."
python backend/scripts/seed_brazilian_calendar.py

echo "✅ Temporal features database setup complete!"
```

**Run Command:**
```bash
chmod +x backend/scripts/setup_temporal_features.sh
./backend/scripts/setup_temporal_features.sh
```

---

## ✅ Verification Queries

### Check Calendar Dimension
```sql
SELECT COUNT(*) as total_dates,
       COUNT(*) FILTER (WHERE is_holiday) as holidays,
       COUNT(*) FILTER (WHERE is_carnaval) as carnaval_days,
       COUNT(*) FILTER (WHERE is_chuva_sazonal) as rainy_season_days
FROM core.dim_calendar
WHERE year = 2025;
```

### Check Brazilian Calendar
```sql
SELECT COUNT(*) as total_events,
       COUNT(*) FILTER (WHERE is_feriado) as feriados,
       COUNT(*) FILTER (WHERE is_carnaval) as carnaval,
       COUNT(*) FILTER (WHERE is_chuva_sazonal) as chuva_sazonal
FROM analytics.dim_brazilian_calendar
WHERE full_date >= '2025-01-01' AND full_date <= '2025-12-31';
```

### Check Temporal Features Analysis
```sql
SELECT COUNT(*) as total_analyses,
       COUNT(DISTINCT item_id) as unique_items,
       MAX(analysis_date) as latest_analysis
FROM analytics.temporal_features_analysis;
```

---

## 📝 Next Steps

After running these scripts:

1. **Verify Data**: Run verification queries above
2. **Test API**: Start backend and test `/api/v1/features/temporal/summary`
3. **Test Frontend**: Verify temporal features page loads with real data
4. **Calculate Features**: Run temporal feature calculator for items with demand data

---

**Last Updated:** 2025-11-18  
**Version:** 1.0.0

