# Nova Corrente — Complete Database Design Specification
## Production-Grade Database Architecture for Fullstack App & AI Agent Integration

**Version:** 2.0.0  
**Date:** 2025-11-12  
**Status:** ✅ **PRODUCTION-READY DESIGN**  
**Target:** PostgreSQL 14+ / MySQL 8.0+ (Dual Support)

---

## 📊 Executive Summary

This document provides a **complete, production-grade database design** optimized for:
- **Fullstack Application**: Fast API responses, efficient queries, real-time updates
- **AI Agent Integration**: Structured data access, semantic search, agent-friendly schemas
- **ML Pipeline**: Feature store, model registry, prediction storage
- **Scalability**: Partitioning, indexing, caching strategies
- **Performance**: Sub-100ms query times, optimized for dashboard workloads

### Key Design Principles

1. **Star Schema Foundation**: Dimensional modeling for analytics
2. **Hybrid Approach**: OLTP (core) + OLAP (analytics) schemas
3. **Partitioning Strategy**: Time-based partitioning for fact tables
4. **JSONB Flexibility**: Semi-structured data for features & metadata
5. **AI-Ready**: Vector embeddings, semantic search, agent-friendly APIs
6. **Multi-Database Support**: PostgreSQL (primary) + MySQL (legacy compatibility)

---

## 🗄️ Database Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    DATABASE LAYERS                           │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   CORE       │  │  ANALYTICS   │  │   SUPPORT    │     │
│  │  (OLTP)      │  │  (OLAP)      │  │  (Metadata)  │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│         │                 │                  │              │
│         └─────────────────┴──────────────────┘              │
│                            │                                │
│                    ┌───────▼────────┐                       │
│                    │  STAGING       │                       │
│                    │  (ETL Layer)   │                       │
│                    └────────────────┘                       │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Schema Organization

| Schema | Purpose | Tables | Access Pattern |
|--------|---------|--------|----------------|
| **core** | Operational data (OLTP) | Dimensions, Facts (partitioned) | High-frequency reads/writes |
| **analytics** | ML & Analytics (OLAP) | Forecasts, Features, Models | Batch writes, read-heavy |
| **support** | Metadata & Config | Users, Audit, Config | Low-frequency updates |
| **staging** | ETL Landing Zone | Raw imports, temp tables | Write-heavy, periodic cleanup |

---

## 📐 Core Schema Design

### 1. Calendar Dimension

**Purpose**: Pre-computed date attributes for all time-based queries

```sql
CREATE TABLE core.dim_calendar (
  date_id SERIAL PRIMARY KEY,
  full_date DATE UNIQUE NOT NULL,
  
  -- Temporal Attributes
  year SMALLINT NOT NULL,
  month SMALLINT NOT NULL CHECK (month BETWEEN 1 AND 12),
  quarter SMALLINT NOT NULL CHECK (quarter BETWEEN 1 AND 4),
  week_of_year SMALLINT NOT NULL CHECK (week_of_year BETWEEN 1 AND 53),
  day_of_month SMALLINT NOT NULL CHECK (day_of_month BETWEEN 1 AND 31),
  weekday SMALLINT NOT NULL CHECK (weekday BETWEEN 0 AND 6), -- 0=Monday
  day_of_year SMALLINT NOT NULL CHECK (day_of_year BETWEEN 1 AND 366),
  
  -- Business Attributes
  is_weekend BOOLEAN NOT NULL DEFAULT false,
  is_holiday BOOLEAN NOT NULL DEFAULT false,
  holiday_name TEXT,
  holiday_type TEXT CHECK (holiday_type IN ('NACIONAL', 'REGIONAL', 'MUNICIPAL', NULL)),
  
  -- Brazilian-Specific
  is_carnaval BOOLEAN DEFAULT false,
  is_natal BOOLEAN DEFAULT false,
  is_verao BOOLEAN DEFAULT false, -- Dec-Feb
  is_chuva_sazonal BOOLEAN DEFAULT false, -- May-Aug (Salvador)
  fiscal_year SMALLINT,
  fiscal_quarter SMALLINT,
  
  -- ML Features
  seasonality_factor DECIMAL(5,4) DEFAULT 1.0, -- Normalized seasonality
  demand_multiplier DECIMAL(5,4) DEFAULT 1.0, -- Historical demand impact
  
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  -- Indexes
  CONSTRAINT chk_date_valid CHECK (full_date >= '2020-01-01')
);

-- Indexes for fast lookups
CREATE INDEX ix_dim_calendar_date ON core.dim_calendar(full_date);
CREATE INDEX ix_dim_calendar_year_month ON core.dim_calendar(year, month);
CREATE INDEX ix_dim_calendar_weekday ON core.dim_calendar(weekday) WHERE is_weekend = false;
CREATE INDEX ix_dim_calendar_holiday ON core.dim_calendar(is_holiday) WHERE is_holiday = true;
```

**AI Agent Integration**: Pre-computed attributes enable fast date filtering without complex calculations.

---

### 2. Item Dimension

**Purpose**: Material/item master data with ML-enhanced attributes

```sql
CREATE TABLE core.dim_item (
  item_id SERIAL PRIMARY KEY,
  sku TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  description TEXT,
  
  -- Hierarchical Classification
  family TEXT NOT NULL, -- e.g., 'MATERIAL_ELETRICO', 'FERRAMENTAS'
  category TEXT,
  subcategory TEXT,
  
  -- Business Attributes
  unit_measure TEXT NOT NULL DEFAULT 'UN',
  abc_class CHAR(1) CHECK (abc_class IN ('A', 'B', 'C')),
  criticality SMALLINT CHECK (criticality BETWEEN 0 AND 10),
  tier_level TEXT CHECK (tier_level IN ('TIER_1', 'TIER_2', 'TIER_3')) DEFAULT 'TIER_3',
  
  -- ML-Enhanced Attributes
  reorder_point NUMERIC(18,4),
  safety_stock NUMERIC(18,4),
  lead_time_avg_days NUMERIC(5,2),
  rotatividade_anual NUMERIC(10,2),
  score_importancia NUMERIC(5,2) CHECK (score_importancia BETWEEN 0 AND 100),
  
  -- SLA Attributes
  sla_target_percent NUMERIC(5,2) DEFAULT 98.00,
  sla_penalty_brl_per_hour NUMERIC(15,2) DEFAULT 0,
  disponibilidade_target NUMERIC(5,2) DEFAULT 99.50,
  
  -- Status
  active BOOLEAN NOT NULL DEFAULT true,
  min_order_qty NUMERIC(18,4),
  max_order_qty NUMERIC(18,4),
  
  -- Flexible Attributes (JSONB for extensibility)
  extra_attributes JSONB NOT NULL DEFAULT '{}'::jsonb,
  
  -- Timestamps
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  last_ml_update TIMESTAMP -- Last ML feature update
  
  -- AI Agent: Semantic search support
  -- embedding vector(1536) -- OpenAI embeddings for semantic search
);

-- Indexes
CREATE INDEX ix_dim_item_sku ON core.dim_item(sku);
CREATE INDEX ix_dim_item_family ON core.dim_item(family);
CREATE INDEX ix_dim_item_abc ON core.dim_item(abc_class);
CREATE INDEX ix_dim_item_tier ON core.dim_item(tier_level);
CREATE INDEX ix_dim_item_active ON core.dim_item(active) WHERE active = true;
CREATE INDEX gin_dim_item_attrs ON core.dim_item USING GIN (extra_attributes);
-- CREATE INDEX ivfflat_dim_item_embedding ON core.dim_item USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100); -- For semantic search
```

**AI Agent Integration**: 
- JSONB `extra_attributes` for flexible metadata
- Vector embeddings (optional) for semantic search
- Pre-computed ML attributes reduce agent computation

---

### 3. Site Dimension

**Purpose**: Location/tower master data with geographic attributes

```sql
CREATE TABLE core.dim_site (
  site_id SERIAL PRIMARY KEY,
  code TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  
  -- Geographic Attributes
  region_id INT REFERENCES core.dim_region(region_id),
  state_code CHAR(2), -- BR state code
  city TEXT,
  latitude NUMERIC(9,6),
  longitude NUMERIC(9,6),
  
  -- Site Classification
  site_type TEXT CHECK (site_type IN ('WAREHOUSE', 'STORE', 'DISTRIBUTION_CENTER', 'TOWER', 'BASE_STATION')),
  tower_type TEXT, -- For telecom towers
  coverage_area_km2 NUMERIC(10,2),
  
  -- Operational Attributes
  active BOOLEAN NOT NULL DEFAULT true,
  capacity_units NUMERIC(18,4),
  current_utilization_percent NUMERIC(5,2),
  
  -- ML Attributes
  demand_volatility_score NUMERIC(5,2), -- Historical demand variance
  weather_risk_score NUMERIC(5,2), -- Climate impact risk
  
  -- Metadata
  extra_attributes JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX ix_dim_site_region ON core.dim_site(region_id);
CREATE INDEX ix_dim_site_type ON core.dim_site(site_type);
CREATE INDEX ix_dim_site_active ON core.dim_site(active) WHERE active = true;
CREATE INDEX ix_dim_site_location ON core.dim_site(latitude, longitude); -- For geo queries
CREATE INDEX gin_dim_site_attrs ON core.dim_site USING GIN (extra_attributes);
```

**AI Agent Integration**: Geographic coordinates enable spatial queries for regional analysis.

---

### 4. Supplier Dimension

**Purpose**: Supplier master data with performance metrics

```sql
CREATE TABLE core.dim_supplier (
  supplier_id SERIAL PRIMARY KEY,
  code TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  
  -- Classification
  supplier_type TEXT CHECK (supplier_type IN ('DOMESTIC', 'IMPORT', 'HYBRID')),
  region TEXT, -- Supplier region
  
  -- Performance Metrics
  reliability_score NUMERIC(5,2) CHECK (reliability_score BETWEEN 0 AND 100),
  avg_lead_time_days INTEGER,
  lead_time_std_days NUMERIC(5,2),
  on_time_delivery_rate NUMERIC(5,2) CHECK (on_time_delivery_rate BETWEEN 0 AND 100),
  quality_score NUMERIC(5,2) CHECK (quality_score BETWEEN 0 AND 100),
  
  -- Financial
  payment_terms_days INTEGER DEFAULT 30,
  credit_limit_brl NUMERIC(18,2),
  
  -- Status
  active BOOLEAN NOT NULL DEFAULT true,
  evaluation TEXT CHECK (evaluation IN ('EXCELENTE', 'BOM', 'REGULAR', 'RUIM')) DEFAULT 'REGULAR',
  
  -- Metadata
  contact_email TEXT,
  contact_phone TEXT,
  extra_attributes JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX ix_dim_supplier_type ON core.dim_supplier(supplier_type);
CREATE INDEX ix_dim_supplier_reliability ON core.dim_supplier(reliability_score DESC);
CREATE INDEX ix_dim_supplier_active ON core.dim_supplier(active) WHERE active = true;
```

---

### 5. Demand Fact Table (Partitioned)

**Purpose**: Daily demand transactions (high-volume, time-partitioned)

```sql
CREATE TABLE core.fact_demand_daily (
  demand_id BIGSERIAL,
  full_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  item_id INT NOT NULL REFERENCES core.dim_item(item_id),
  site_id INT NOT NULL REFERENCES core.dim_site(site_id),
  supplier_id INT REFERENCES core.dim_supplier(supplier_id),
  
  -- Demand Metrics
  quantity NUMERIC(18,4) NOT NULL CHECK (quantity >= 0),
  unit_cost NUMERIC(18,4),
  total_cost NUMERIC(18,4) GENERATED ALWAYS AS (quantity * unit_cost) STORED,
  
  -- Operational Context
  lead_time_days INTEGER,
  order_type TEXT CHECK (order_type IN ('REGULAR', 'URGENT', 'PREVENTIVE', 'CORRECTIVE')),
  
  -- ML Context
  demand_category TEXT, -- 'NORMAL', 'SPIKE', 'ANOMALY'
  anomaly_score NUMERIC(5,4), -- ML-detected anomaly probability
  
  -- Flexible Attributes
  extra_attributes JSONB NOT NULL DEFAULT '{}'::jsonb,
  
  -- Timestamps
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  PRIMARY KEY (demand_id, full_date)
) PARTITION BY RANGE (full_date);

-- Monthly Partitions (auto-created via function)
CREATE TABLE core.fact_demand_daily_2025_01 PARTITION OF core.fact_demand_daily
  FOR VALUES FROM ('2025-01-01') TO ('2025-02-01');
CREATE TABLE core.fact_demand_daily_2025_02 PARTITION OF core.fact_demand_daily
  FOR VALUES FROM ('2025-02-01') TO ('2025-03-01');
-- ... additional partitions created automatically

-- Indexes (created on each partition)
CREATE INDEX ix_fact_demand_date ON core.fact_demand_daily(full_date);
CREATE INDEX ix_fact_demand_item ON core.fact_demand_daily(item_id);
CREATE INDEX ix_fact_demand_site ON core.fact_demand_daily(site_id);
CREATE INDEX ix_fact_demand_composite ON core.fact_demand_daily(item_id, site_id, full_date);
CREATE INDEX ix_fact_demand_supplier ON core.fact_demand_daily(supplier_id) WHERE supplier_id IS NOT NULL;
CREATE INDEX gin_fact_demand_attrs ON core.fact_demand_daily USING GIN (extra_attributes);
```

**Partitioning Strategy**: 
- **Monthly partitions** for optimal query performance
- **Auto-creation function** creates partitions 3 months ahead
- **Old partition archival** after 2 years

**AI Agent Integration**: Partitioned tables enable fast time-range queries for trend analysis.

---

### 6. Inventory Fact Table (Partitioned)

**Purpose**: Daily inventory snapshots

```sql
CREATE TABLE core.fact_inventory_daily (
  inventory_id BIGSERIAL,
  full_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  item_id INT NOT NULL REFERENCES core.dim_item(item_id),
  site_id INT NOT NULL REFERENCES core.dim_site(site_id),
  
  -- Inventory Metrics
  current_stock NUMERIC(18,4) NOT NULL,
  safety_stock NUMERIC(18,4),
  reorder_point NUMERIC(18,4),
  max_stock NUMERIC(18,4),
  
  -- Calculated Metrics
  days_to_rupture INTEGER GENERATED ALWAYS AS (
    CASE 
      WHEN current_stock > 0 AND (SELECT AVG(quantity) FROM core.fact_demand_daily 
                                  WHERE item_id = core.fact_inventory_daily.item_id 
                                  AND site_id = core.fact_inventory_daily.site_id 
                                  AND full_date >= CURRENT_DATE - INTERVAL '30 days') > 0
      THEN FLOOR(current_stock / NULLIF((SELECT AVG(quantity) FROM core.fact_demand_daily 
                                         WHERE item_id = core.fact_inventory_daily.item_id 
                                         AND site_id = core.fact_inventory_daily.site_id 
                                         AND full_date >= CURRENT_DATE - INTERVAL '30 days'), 0))
      ELSE NULL
    END
  ) STORED,
  
  -- Status
  stock_status TEXT CHECK (stock_status IN ('NORMAL', 'LOW', 'CRITICAL', 'OUT_OF_STOCK')) DEFAULT 'NORMAL',
  
  -- Timestamps
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  PRIMARY KEY (inventory_id, full_date)
) PARTITION BY RANGE (full_date);

-- Partitions (similar to demand)
CREATE TABLE core.fact_inventory_daily_2025_01 PARTITION OF core.fact_inventory_daily
  FOR VALUES FROM ('2025-01-01') TO ('2025-02-01');

-- Indexes
CREATE INDEX ix_fact_inventory_date ON core.fact_inventory_daily(full_date);
CREATE INDEX ix_fact_inventory_item_site ON core.fact_inventory_daily(item_id, site_id);
CREATE INDEX ix_fact_inventory_status ON core.fact_inventory_daily(stock_status) WHERE stock_status IN ('LOW', 'CRITICAL', 'OUT_OF_STOCK');
```

---

## 📊 Analytics Schema Design

### 7. Forecasts Table

**Purpose**: ML model predictions with confidence intervals

```sql
CREATE TABLE analytics.forecasts (
  forecast_id BIGSERIAL PRIMARY KEY,
  full_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  item_id INT NOT NULL REFERENCES core.dim_item(item_id),
  site_id INT NOT NULL REFERENCES core.dim_site(site_id),
  
  -- Forecast Horizon
  horizon_days SMALLINT NOT NULL CHECK (horizon_days > 0),
  
  -- Prophet Forecast
  yhat NUMERIC(18,4) NOT NULL, -- Point forecast
  yhat_lower NUMERIC(18,4), -- Lower bound (95% CI)
  yhat_upper NUMERIC(18,4), -- Upper bound (95% CI)
  
  -- Alternative Models
  arima_forecast NUMERIC(18,4),
  xgboost_forecast NUMERIC(18,4),
  ensemble_forecast NUMERIC(18,4), -- Weighted ensemble
  
  -- Model Metadata
  model_tag TEXT NOT NULL, -- e.g., 'prophet_v2.1', 'ensemble_v1.0'
  model_version TEXT,
  confidence_level NUMERIC(5,2) DEFAULT 0.95,
  
  -- Performance Metrics
  mae NUMERIC(18,4), -- Mean Absolute Error (if backtesting)
  mape NUMERIC(5,2), -- Mean Absolute Percentage Error
  rmse NUMERIC(18,4), -- Root Mean Squared Error
  
  -- Timestamps
  computed_at TIMESTAMP NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX ix_forecasts_item_site_date ON analytics.forecasts(item_id, site_id, full_date);
CREATE INDEX ix_forecasts_horizon ON analytics.forecasts(horizon_days);
CREATE INDEX ix_forecasts_computed ON analytics.forecasts(computed_at DESC);
CREATE INDEX ix_forecasts_model ON analytics.forecasts(model_tag);
```

**AI Agent Integration**: Structured forecast data enables agents to reason about future demand scenarios.

---

### 8. Features Store (JSONB)

**Purpose**: Flexible ML feature storage

```sql
CREATE TABLE analytics.features_store (
  feature_id BIGSERIAL PRIMARY KEY,
  full_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  item_id INT NOT NULL REFERENCES core.dim_item(item_id),
  site_id INT REFERENCES core.dim_site(site_id),
  
  -- Feature Categories (125+ features total)
  features JSONB NOT NULL,
  /*
  Example structure:
  {
    "temporal": {
      "lag_7d": 100.5,
      "rolling_mean_30d": 95.2,
      "seasonality_factor": 1.15
    },
    "climate": {
      "rainfall_mm": 25.3,
      "temperature_c": 28.5,
      "corrosion_risk": 0.3
    },
    "economic": {
      "fx_rate_brl_usd": 5.25,
      "inflation_rate": 4.5,
      "fx_volatility": 0.12
    },
    "5g": {
      "coverage_percent": 45.2,
      "expansion_index": 0.65
    },
    "sla": {
      "sla_risk_score": 0.15,
      "breach_probability": 0.05
    }
  }
  */
  
  -- Metadata
  schema_version TEXT DEFAULT 'v1.0',
  feature_categories TEXT[], -- Array of categories: ['temporal', 'climate', 'economic']
  computed_at TIMESTAMP NOT NULL,
  valid_until TIMESTAMP,
  
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX ix_features_store_date ON analytics.features_store(full_date);
CREATE INDEX ix_features_store_item_site ON analytics.features_store(item_id, site_id);
CREATE INDEX ix_features_store_computed ON analytics.features_store(computed_at DESC);
CREATE INDEX gin_features_store_features ON analytics.features_store USING GIN (features);
CREATE INDEX gin_features_store_categories ON analytics.features_store USING GIN (feature_categories);
```

**AI Agent Integration**: JSONB structure allows agents to query specific feature categories without full table scans.

---

### 9. Model Registry

**Purpose**: ML model versioning and metadata

```sql
CREATE TABLE analytics.model_registry (
  model_id SERIAL PRIMARY KEY,
  model_name TEXT NOT NULL,
  model_type TEXT NOT NULL CHECK (model_type IN ('PROPHET', 'ARIMA', 'XGBOOST', 'LSTM', 'ENSEMBLE')),
  model_version TEXT NOT NULL,
  
  -- Training Metadata
  training_date DATE NOT NULL,
  training_data_range_start DATE,
  training_data_range_end DATE,
  feature_set_version TEXT,
  
  -- Performance Metrics
  validation_mae NUMERIC(18,4),
  validation_mape NUMERIC(5,2),
  validation_rmse NUMERIC(18,4),
  cross_validation_score NUMERIC(5,4),
  
  -- Model Artifacts
  model_path TEXT, -- Path to .pkl or model file
  scaler_path TEXT, -- Path to scaler file
  feature_importance JSONB, -- Feature importance scores
  
  -- Status
  status TEXT CHECK (status IN ('TRAINING', 'VALIDATING', 'PRODUCTION', 'DEPRECATED', 'ARCHIVED')) DEFAULT 'TRAINING',
  is_active BOOLEAN DEFAULT false,
  
  -- Metadata
  hyperparameters JSONB,
  training_config JSONB,
  notes TEXT,
  
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX ix_model_registry_type ON analytics.model_registry(model_type);
CREATE INDEX ix_model_registry_status ON analytics.model_registry(status);
CREATE INDEX ix_model_registry_active ON analytics.model_registry(is_active) WHERE is_active = true;
CREATE INDEX ix_model_registry_training_date ON analytics.model_registry(training_date DESC);
```

---

### 10. Prescriptive Recommendations

**Purpose**: AI-generated action recommendations

```sql
CREATE TABLE analytics.prescriptive_recommendations (
  recommendation_id BIGSERIAL PRIMARY KEY,
  item_id INT NOT NULL REFERENCES core.dim_item(item_id),
  site_id INT NOT NULL REFERENCES core.dim_site(site_id),
  
  -- Recommendation Details
  recommendation_type TEXT NOT NULL CHECK (recommendation_type IN ('REORDER', 'INCREASE_SAFETY_STOCK', 'CHANGE_SUPPLIER', 'EXPEDITE_ORDER', 'DEFER_ORDER')),
  priority TEXT CHECK (priority IN ('CRITICAL', 'HIGH', 'MEDIUM', 'LOW')) DEFAULT 'MEDIUM',
  
  -- Action Details
  suggested_quantity NUMERIC(18,4),
  suggested_supplier_id INT REFERENCES core.dim_supplier(supplier_id),
  suggested_reorder_date DATE,
  expected_impact_brl NUMERIC(18,2), -- Expected cost savings/avoidance
  
  -- Reasoning
  reasoning_text TEXT, -- Human-readable explanation
  reasoning_factors JSONB, -- Structured factors: {"stockout_risk": 0.85, "sla_penalty_risk": 0.60}
  
  -- Status
  status TEXT CHECK (status IN ('PENDING', 'APPROVED', 'REJECTED', 'EXECUTED', 'EXPIRED')) DEFAULT 'PENDING',
  approved_by INT, -- User ID
  approved_at TIMESTAMP,
  executed_at TIMESTAMP,
  
  -- AI Agent Metadata
  generated_by TEXT DEFAULT 'ml_pipeline', -- 'ml_pipeline', 'ai_agent', 'human'
  confidence_score NUMERIC(5,4), -- Agent confidence (0-1)
  
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX ix_prescriptive_item_site ON analytics.prescriptive_recommendations(item_id, site_id);
CREATE INDEX ix_prescriptive_status ON analytics.prescriptive_recommendations(status) WHERE status = 'PENDING';
CREATE INDEX ix_prescriptive_priority ON analytics.prescriptive_recommendations(priority, status);
CREATE INDEX ix_prescriptive_created ON analytics.prescriptive_recommendations(created_at DESC);
```

**AI Agent Integration**: Structured recommendations enable agents to understand and act on prescriptive insights.

---

## 🌍 External Data Integration Tables

### 11. Climate Data (INMET)

```sql
CREATE TABLE analytics.dim_climate (
  climate_id SERIAL PRIMARY KEY,
  full_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  region_code TEXT NOT NULL, -- e.g., 'SALVADOR_BA'
  
  -- Weather Metrics
  temperature_avg_c NUMERIC(5,2),
  temperature_max_c NUMERIC(5,2),
  temperature_min_c NUMERIC(5,2),
  precipitation_mm NUMERIC(8,2),
  humidity_percent NUMERIC(5,2),
  wind_speed_kmh NUMERIC(5,2),
  
  -- Calculated Features
  is_extreme_heat BOOLEAN DEFAULT false, -- > 35°C
  is_cold_weather BOOLEAN DEFAULT false, -- < 20°C
  is_heavy_rain BOOLEAN DEFAULT false, -- > 50mm
  is_intense_rain BOOLEAN DEFAULT false, -- > 100mm
  corrosion_risk_score NUMERIC(3,2) DEFAULT 0.0, -- 0-1
  field_work_disruption_score NUMERIC(3,2) DEFAULT 0.0, -- 0-1
  
  -- Metadata
  source TEXT DEFAULT 'INMET',
  data_quality_score NUMERIC(3,2), -- 0-1
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  UNIQUE (full_date, region_code)
);

CREATE INDEX ix_dim_climate_date ON analytics.dim_climate(full_date);
CREATE INDEX ix_dim_climate_region ON analytics.dim_climate(region_code);
CREATE INDEX ix_dim_climate_heavy_rain ON analytics.dim_climate(is_heavy_rain) WHERE is_heavy_rain = true;
```

---

### 12. Economic Indicators (BACEN)

```sql
CREATE TABLE analytics.dim_economic (
  economic_id SERIAL PRIMARY KEY,
  full_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  
  -- Economic Metrics
  fx_rate_brl_usd NUMERIC(8,4),
  inflation_rate_monthly NUMERIC(5,4), -- IPCA monthly
  inflation_rate_annual NUMERIC(5,2), -- IPCA 12 months
  selic_rate NUMERIC(5,2),
  pib_growth_percent NUMERIC(5,2),
  consumption_index NUMERIC(8,4),
  
  -- Calculated Features
  fx_volatility_30d NUMERIC(5,4), -- 30-day rolling std dev
  is_high_inflation BOOLEAN DEFAULT false, -- > 6% annual
  is_currency_devaluation BOOLEAN DEFAULT false, -- > 5% devaluation
  economic_stress_index NUMERIC(3,2), -- 0-1 composite index
  
  -- Metadata
  source TEXT DEFAULT 'BACEN',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  UNIQUE (full_date)
);

CREATE INDEX ix_dim_economic_date ON analytics.dim_economic(full_date);
CREATE INDEX ix_dim_economic_fx ON analytics.dim_economic(fx_rate_brl_usd);
```

---

### 13. 5G Expansion Data (ANATEL)

```sql
CREATE TABLE analytics.dim_5g_expansion (
  expansion_id SERIAL PRIMARY KEY,
  full_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  region_code TEXT, -- City/region code
  
  -- 5G Metrics
  coverage_percent NUMERIC(5,2), -- 5G coverage %
  investment_brl_billions NUMERIC(10,2),
  towers_5g_active INTEGER,
  municipalities_5g INTEGER,
  avg_speed_mbps NUMERIC(8,2),
  
  -- Calculated Features
  is_5g_milestone BOOLEAN DEFAULT false,
  expansion_rate_percent NUMERIC(5,2),
  equipment_demand_multiplier NUMERIC(4,2) DEFAULT 1.0, -- 1.0x - 2.5x
  
  -- Metadata
  source TEXT DEFAULT 'ANATEL',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  UNIQUE (full_date, region_code)
);

CREATE INDEX ix_dim_5g_date ON analytics.dim_5g_expansion(full_date);
CREATE INDEX ix_dim_5g_region ON analytics.dim_5g_expansion(region_code);
```

---

## 🤖 AI Agent Integration Layer

### 14. Agent Query Log

**Purpose**: Track AI agent queries for optimization

```sql
CREATE TABLE support.agent_query_log (
  query_id BIGSERIAL PRIMARY KEY,
  agent_id TEXT NOT NULL, -- Agent identifier
  query_type TEXT NOT NULL, -- 'SEMANTIC_SEARCH', 'FORECAST_QUERY', 'RECOMMENDATION_REQUEST'
  
  -- Query Details
  query_text TEXT,
  query_embedding vector(1536), -- OpenAI embedding
  query_filters JSONB, -- Structured filters
  
  -- Response
  response_time_ms INTEGER,
  results_count INTEGER,
  response_data JSONB, -- Cached response structure
  
  -- Performance
  cache_hit BOOLEAN DEFAULT false,
  query_complexity_score INTEGER, -- 1-10
  
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX ix_agent_query_agent ON support.agent_query_log(agent_id);
CREATE INDEX ix_agent_query_type ON support.agent_query_log(query_type);
CREATE INDEX ix_agent_query_created ON support.agent_query_log(created_at DESC);
-- CREATE INDEX ivfflat_agent_query_embedding ON support.agent_query_log USING ivfflat (query_embedding vector_cosine_ops) WITH (lists = 100);
```

---

### 15. Agent Actions

**Purpose**: Track AI agent actions for audit

```sql
CREATE TABLE support.agent_actions (
  action_id BIGSERIAL PRIMARY KEY,
  agent_id TEXT NOT NULL,
  action_type TEXT NOT NULL CHECK (action_type IN ('CREATE_RECOMMENDATION', 'UPDATE_FORECAST', 'TRIGGER_ALERT', 'EXECUTE_ORDER')),
  
  -- Action Details
  target_entity_type TEXT, -- 'item', 'site', 'supplier', 'forecast'
  target_entity_id INTEGER,
  action_data JSONB, -- Action payload
  
  -- Status
  status TEXT CHECK (status IN ('PENDING', 'EXECUTED', 'FAILED', 'REJECTED')) DEFAULT 'PENDING',
  error_message TEXT,
  
  -- Approval (if required)
  requires_approval BOOLEAN DEFAULT false,
  approved_by INT, -- User ID
  approved_at TIMESTAMP,
  
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  executed_at TIMESTAMP
);

CREATE INDEX ix_agent_actions_agent ON support.agent_actions(agent_id);
CREATE INDEX ix_agent_actions_status ON support.agent_actions(status) WHERE status = 'PENDING';
CREATE INDEX ix_agent_actions_created ON support.agent_actions(created_at DESC);
```

---

## 🔌 BFF (Backend-for-Frontend) API Design

### API Endpoint Structure

```
/api/v1/
├── /dashboard
│   ├── GET /summary → Dashboard KPIs
│   ├── GET /alerts → Critical alerts
│   └── GET /forecasts/overview → Forecast summary
├── /features
│   ├── GET /temporal/summary → Temporal features
│   ├── GET /climate/impacts → Climate impacts
│   ├── GET /economic/shocks → Economic shocks
│   ├── GET /5g/expansion → 5G expansion data
│   ├── GET /lead-time/analysis → Lead time analysis
│   ├── GET /sla/risks → SLA risk analysis
│   ├── GET /hierarchical/rollup → Hierarchical rollups
│   ├── GET /categorical/importance → Feature importance
│   └── GET /business/kpis → Business KPIs
├── /main
│   ├── GET /modelos/performance → Model performance
│   ├── GET /clustering/equipment-failure → Equipment clusters
│   └── GET /prescritivo/recommendations → Prescriptive recommendations
└── /ai-agent
    ├── POST /query → Semantic query endpoint
    ├── GET /recommendations → Agent-generated recommendations
    └── POST /actions → Execute agent actions
```

### Example BFF Endpoint Implementation

```python
# backend/bff/endpoints/dashboard.py
from fastapi import APIRouter, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date, timedelta

router = APIRouter(prefix="/api/v1/dashboard", tags=["dashboard"])

@router.get("/summary")
async def get_dashboard_summary(
    db: Session = Depends(get_db),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None)
):
    """
    Get dashboard summary KPIs.
    Optimized query with materialized view.
    """
    if not start_date:
        start_date = date.today() - timedelta(days=30)
    if not end_date:
        end_date = date.today()
    
    # Use materialized view for performance
    query = """
    SELECT 
        COUNT(DISTINCT item_id) as total_items,
        COUNT(DISTINCT site_id) as total_sites,
        SUM(quantity) as total_demand,
        AVG(quantity) as avg_daily_demand,
        COUNT(*) FILTER (WHERE stock_status IN ('LOW', 'CRITICAL')) as critical_alerts
    FROM analytics.dashboard_summary_mv
    WHERE full_date BETWEEN :start_date AND :end_date
    """
    
    result = db.execute(text(query), {"start_date": start_date, "end_date": end_date}).fetchone()
    
    return {
        "total_items": result.total_items,
        "total_sites": result.total_sites,
        "total_demand": float(result.total_demand),
        "avg_daily_demand": float(result.avg_daily_demand),
        "critical_alerts": result.critical_alerts,
        "generated_at": datetime.utcnow().isoformat()
    }
```

---

## 📈 Performance Optimization Strategies

### 1. Materialized Views

```sql
-- Dashboard Summary Materialized View
CREATE MATERIALIZED VIEW analytics.dashboard_summary_mv AS
SELECT 
    d.full_date,
    d.item_id,
    d.site_id,
    d.quantity,
    i.family,
    i.abc_class,
    inv.stock_status,
    f.yhat as forecast_value
FROM core.fact_demand_daily d
JOIN core.dim_item i ON d.item_id = i.item_id
LEFT JOIN core.fact_inventory_daily inv ON d.item_id = inv.item_id AND d.site_id = inv.site_id AND d.full_date = inv.full_date
LEFT JOIN analytics.forecasts f ON d.item_id = f.item_id AND d.site_id = f.site_id AND d.full_date = f.full_date
WHERE d.full_date >= CURRENT_DATE - INTERVAL '90 days';

CREATE UNIQUE INDEX ON analytics.dashboard_summary_mv (full_date, item_id, site_id);
CREATE INDEX ON analytics.dashboard_summary_mv (family, abc_class);
CREATE INDEX ON analytics.dashboard_summary_mv (stock_status);

-- Refresh strategy: Daily at 2 AM
-- REFRESH MATERIALIZED VIEW CONCURRENTLY analytics.dashboard_summary_mv;
```

### 2. Indexing Strategy

**Composite Indexes for Common Queries:**
```sql
-- Time-series queries
CREATE INDEX ix_demand_item_site_date ON core.fact_demand_daily(item_id, site_id, full_date DESC);

-- Family aggregations
CREATE INDEX ix_demand_family_date ON core.fact_demand_daily(item_id, full_date) 
INCLUDE (quantity) WHERE full_date >= CURRENT_DATE - INTERVAL '365 days';

-- Critical alerts
CREATE INDEX ix_inventory_critical ON core.fact_inventory_daily(item_id, site_id, full_date) 
WHERE stock_status IN ('LOW', 'CRITICAL', 'OUT_OF_STOCK');
```

### 3. Partitioning Maintenance

```sql
-- Auto-create partitions function
CREATE OR REPLACE FUNCTION create_monthly_partitions()
RETURNS void AS $$
DECLARE
    start_date date;
    end_date date;
    partition_name text;
BEGIN
    FOR i IN 0..3 LOOP
        start_date := date_trunc('month', CURRENT_DATE + (i || ' months')::interval);
        end_date := start_date + interval '1 month';
        partition_name := 'fact_demand_daily_' || to_char(start_date, 'YYYY_MM');
        
        EXECUTE format('
            CREATE TABLE IF NOT EXISTS core.%I PARTITION OF core.fact_demand_daily
            FOR VALUES FROM (%L) TO (%L)',
            partition_name, start_date, end_date
        );
    END LOOP;
END;
$$ LANGUAGE plpgsql;

-- Schedule via cron or pg_cron
```

### 4. Caching Strategy (Redis)

**Cache Keys:**
- `dashboard:summary:{start_date}:{end_date}` → TTL: 5 minutes
- `forecasts:{item_id}:{site_id}:{horizon}` → TTL: 1 hour
- `features:{item_id}:{site_id}:{date}` → TTL: 1 hour
- `alerts:critical` → TTL: 1 minute

---

## 🔄 Data Pipeline Integration

### ETL Flow

```
External APIs (INMET, BACEN, ANATEL)
    ↓
Staging Schema (raw imports)
    ↓
Data Validation & Transformation
    ↓
Core Schema (dimensions + facts)
    ↓
Feature Engineering
    ↓
Analytics Schema (features, forecasts)
    ↓
Materialized Views Refresh
    ↓
BFF API Layer
    ↓
Frontend / AI Agents
```

### Data Contracts

**TypeScript Interfaces** (for frontend):
```typescript
// frontend/src/types/database.ts
export interface DashboardSummary {
  total_items: number;
  total_sites: number;
  total_demand: number;
  avg_daily_demand: number;
  critical_alerts: number;
  generated_at: string;
}

export interface Forecast {
  forecast_id: number;
  full_date: string;
  item_id: number;
  site_id: number;
  horizon_days: number;
  yhat: number;
  yhat_lower: number;
  yhat_upper: number;
  model_tag: string;
  confidence_level: number;
}

export interface PrescriptiveRecommendation {
  recommendation_id: number;
  item_id: number;
  site_id: number;
  recommendation_type: 'REORDER' | 'INCREASE_SAFETY_STOCK' | 'CHANGE_SUPPLIER';
  priority: 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW';
  suggested_quantity: number;
  reasoning_text: string;
  confidence_score: number;
}
```

---

## 🚀 Implementation Roadmap

### Phase 1: Core Schema (Week 1)
- [ ] Create core schema (dimensions + fact tables)
- [ ] Set up partitioning for fact tables
- [ ] Create indexes
- [ ] Populate calendar dimension (2020-2030)

### Phase 2: Analytics Schema (Week 2)
- [ ] Create analytics schema (forecasts, features, models)
- [ ] Set up feature store (JSONB)
- [ ] Create model registry
- [ ] Implement prescriptive recommendations table

### Phase 3: External Data Integration (Week 3)
- [ ] Create climate dimension table
- [ ] Create economic dimension table
- [ ] Create 5G expansion dimension table
- [ ] Set up ETL pipelines for external APIs

### Phase 4: AI Agent Integration (Week 4)
- [ ] Create agent query log table
- [ ] Create agent actions table
- [ ] Implement semantic search indexes (vector embeddings)
- [ ] Set up agent API endpoints

### Phase 5: Performance Optimization (Week 5)
- [ ] Create materialized views
- [ ] Implement caching strategy (Redis)
- [ ] Set up partition auto-creation
- [ ] Performance testing & tuning

### Phase 6: BFF API Layer (Week 6)
- [ ] Implement dashboard endpoints
- [ ] Implement feature endpoints
- [ ] Implement main route endpoints
- [ ] Set up API documentation (OpenAPI/Swagger)

---

## 📊 Database Sizing Estimates

| Table | Estimated Rows (Year 1) | Growth Rate | Partition Strategy |
|-------|------------------------|-------------|-------------------|
| `fact_demand_daily` | 10M | 10M/year | Monthly partitions |
| `fact_inventory_daily` | 3.6M | 3.6M/year | Monthly partitions |
| `analytics.forecasts` | 50M | 50M/year | No partitioning (indexed) |
| `analytics.features_store` | 10M | 10M/year | No partitioning (JSONB indexed) |
| `analytics.prescriptive_recommendations` | 100K | 100K/year | No partitioning |

**Storage Estimates:**
- Year 1: ~500 GB
- Year 3: ~1.5 TB
- Year 5: ~3 TB

---

## 🔒 Security & Access Control

### Row-Level Security (PostgreSQL)

```sql
-- Enable RLS on sensitive tables
ALTER TABLE analytics.prescriptive_recommendations ENABLE ROW LEVEL SECURITY;

-- Policy: Users can only see recommendations for their assigned sites
CREATE POLICY site_access_policy ON analytics.prescriptive_recommendations
    FOR SELECT
    USING (
        site_id IN (
            SELECT site_id FROM support.user_site_assignments 
            WHERE user_id = current_setting('app.user_id')::int
        )
    );
```

### API Key Authentication

```sql
CREATE TABLE support.api_keys (
    key_id SERIAL PRIMARY KEY,
    key_hash TEXT NOT NULL UNIQUE,
    key_name TEXT NOT NULL,
    permissions JSONB, -- {"read": ["core", "analytics"], "write": []}
    expires_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 📝 Migration Scripts

### Alembic Migration Example

```python
# backend/alembic/versions/002_add_ai_agent_tables.py
"""Add AI agent integration tables

Revision ID: 002
Revises: 001
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

def upgrade():
    # Create agent query log
    op.create_table(
        'agent_query_log',
        sa.Column('query_id', sa.BigInteger(), nullable=False),
        sa.Column('agent_id', sa.Text(), nullable=False),
        sa.Column('query_type', sa.Text(), nullable=False),
        sa.Column('query_text', sa.Text()),
        sa.Column('query_filters', postgresql.JSONB()),
        sa.Column('response_time_ms', sa.Integer()),
        sa.Column('results_count', sa.Integer()),
        sa.Column('cache_hit', sa.Boolean(), default=False),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP')),
        schema='support',
        primary_key=['query_id']
    )
    
    op.create_index('ix_agent_query_agent', 'agent_query_log', ['agent_id'], schema='support')
    op.create_index('ix_agent_query_type', 'agent_query_log', ['query_type'], schema='support')

def downgrade():
    op.drop_table('agent_query_log', schema='support')
```

---

## ✅ Testing Strategy

### Unit Tests
- Schema validation
- Constraint checks
- Index usage verification

### Integration Tests
- ETL pipeline tests
- API endpoint tests
- Query performance tests

### Load Tests
- Concurrent user simulation
- High-volume data ingestion
- Query performance under load

---

## 📚 Documentation

### Database Documentation
- ER diagrams (dbdiagram.io)
- API documentation (OpenAPI/Swagger)
- Data dictionary
- Query examples

### AI Agent Documentation
- Agent API endpoints
- Query patterns
- Action types
- Best practices

---

## 🎯 Success Metrics

### Performance Targets
- **Dashboard queries**: < 100ms (p95)
- **Forecast queries**: < 200ms (p95)
- **Feature store queries**: < 150ms (p95)
- **API response time**: < 300ms (p95)

### Scalability Targets
- **Concurrent users**: 100+
- **Queries per second**: 1000+
- **Data ingestion**: 1M rows/hour

### Reliability Targets
- **Uptime**: 99.9%
- **Data consistency**: 100%
- **Backup frequency**: Daily

---

## 🔗 Related Documents

- [Frontend Data Contract](../bifurcation-b-frontend-ux/cross-cutting/frontend_feature_engineering_masterplan.md)
- [BFF API Design](../bifurcation-b-frontend-ux/cross-cutting/demo_execution_scaffold.md)
- [ML Pipeline Integration](../../../workspace/analysis-reports/NOVA_CORRENTE_ML_PIPELINE_TECH_SPEC.md)
- [Feature Engineering Specs](../features/README.md)

---

## 🎯 Frontend Demo Roadshow Feature Requirements

This section provides comprehensive database requirements for all frontend demo features planned for the roadshow.

---

## 📊 Feature Route Database Tables

### 16. Temporal Features Analysis

**Purpose**: Store temporal pattern analysis for seasonality, weekday trends, and forecast decomposition

```sql
CREATE TABLE analytics.temporal_features_analysis (
  analysis_id BIGSERIAL PRIMARY KEY,
  item_id INT NOT NULL REFERENCES core.dim_item(item_id),
  site_id INT REFERENCES core.dim_site(site_id),
  analysis_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  
  -- Seasonality Metrics
  seasonality_factor_monthly JSONB, -- {1: 0.95, 2: 1.05, ...} monthly multipliers
  seasonality_factor_weekly JSONB, -- {0: 0.9, 1: 1.1, ...} weekday multipliers
  seasonality_strength NUMERIC(5,4), -- 0-1, how strong seasonality is
  
  -- Weekday Trends
  weekday_avg_demand JSONB, -- {0: 100, 1: 120, ...} Monday=0
  weekday_volatility JSONB, -- Standard deviation per weekday
  weekend_boost_factor NUMERIC(5,4), -- Weekend vs weekday multiplier
  
  -- Forecast Decomposition
  trend_component NUMERIC(18,4), -- Long-term trend
  seasonal_component NUMERIC(18,4), -- Seasonal pattern
  residual_component NUMERIC(18,4), -- Unexplained variance
  decomposition_quality_score NUMERIC(5,4), -- R² of decomposition
  
  -- Lag Features
  lag_7d_avg NUMERIC(18,4),
  lag_30d_avg NUMERIC(18,4),
  lag_90d_avg NUMERIC(18,4),
  rolling_mean_7d NUMERIC(18,4),
  rolling_mean_30d NUMERIC(18,4),
  rolling_std_30d NUMERIC(18,4),
  
  -- Holiday Effects
  holiday_impact_multiplier NUMERIC(5,4), -- Demand multiplier during holidays
  carnaval_impact NUMERIC(5,4),
  natal_impact NUMERIC(5,4),
  
  -- Metadata
  computed_at TIMESTAMP NOT NULL,
  model_version TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX ix_temporal_item_site_date ON analytics.temporal_features_analysis(item_id, site_id, analysis_date);
CREATE INDEX ix_temporal_analysis_date ON analytics.temporal_features_analysis(analysis_date DESC);
CREATE INDEX gin_temporal_seasonality_monthly ON analytics.temporal_features_analysis USING GIN (seasonality_factor_monthly);
```

**BFF Endpoint**: `GET /api/v1/features/temporal/summary?item_id={id}&site_id={id}&start_date={date}&end_date={date}`

---

### 17. Climate Impact Analysis

**Purpose**: Store climate impact analysis and weather-driven demand patterns

```sql
CREATE TABLE analytics.climate_impact_analysis (
  impact_id BIGSERIAL PRIMARY KEY,
  item_id INT NOT NULL REFERENCES core.dim_item(item_id),
  site_id INT NOT NULL REFERENCES core.dim_site(site_id),
  full_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  region_code TEXT NOT NULL,
  
  -- Weather Metrics (from dim_climate)
  temperature_avg_c NUMERIC(5,2),
  precipitation_mm NUMERIC(8,2),
  humidity_percent NUMERIC(5,2),
  wind_speed_kmh NUMERIC(5,2),
  
  -- Impact Scores
  rainfall_impact_score NUMERIC(5,4), -- 0-1, how much rainfall affects demand
  temperature_impact_score NUMERIC(5,4),
  humidity_impact_score NUMERIC(5,4),
  wind_impact_score NUMERIC(5,4),
  composite_climate_impact NUMERIC(5,4), -- Weighted composite
  
  -- Demand Impact
  demand_multiplier NUMERIC(5,4), -- Actual demand / expected demand
  demand_delta NUMERIC(18,4), -- Absolute change in demand
  demand_delta_percent NUMERIC(5,2), -- Percentage change
  
  -- Risk Indicators
  corrosion_risk_score NUMERIC(3,2), -- 0-1
  field_work_disruption_score NUMERIC(3,2), -- 0-1
  storm_alert_level TEXT CHECK (storm_alert_level IN ('NONE', 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
  is_storm_event BOOLEAN DEFAULT false,
  
  -- Correlation Metrics
  rainfall_demand_correlation NUMERIC(5,4), -- Historical correlation
  temperature_demand_correlation NUMERIC(5,4),
  
  -- Metadata
  computed_at TIMESTAMP NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX ix_climate_impact_item_site_date ON analytics.climate_impact_analysis(item_id, site_id, full_date);
CREATE INDEX ix_climate_impact_storm ON analytics.climate_impact_analysis(is_storm_event, storm_alert_level) WHERE is_storm_event = true;
CREATE INDEX ix_climate_impact_region ON analytics.climate_impact_analysis(region_code, full_date);
```

**BFF Endpoint**: `GET /api/v1/features/climate/impacts?item_id={id}&site_id={id}&start_date={date}&end_date={date}`

---

### 18. Economic Impact Analysis

**Purpose**: Store economic factor impacts on demand and procurement costs

```sql
CREATE TABLE analytics.economic_impact_analysis (
  impact_id BIGSERIAL PRIMARY KEY,
  item_id INT NOT NULL REFERENCES core.dim_item(item_id),
  full_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  
  -- Economic Metrics (from dim_economic)
  fx_rate_brl_usd NUMERIC(8,4),
  inflation_rate_annual NUMERIC(5,2),
  selic_rate NUMERIC(5,2),
  fx_volatility_30d NUMERIC(5,4),
  
  -- Impact Scores
  fx_impact_score NUMERIC(5,4), -- How FX affects demand
  inflation_impact_score NUMERIC(5,4),
  interest_rate_impact_score NUMERIC(5,4),
  composite_economic_impact NUMERIC(5,4),
  
  -- Procurement Cost Impact
  base_unit_cost_brl NUMERIC(18,4),
  fx_adjusted_cost_brl NUMERIC(18,4), -- Cost adjusted for FX
  inflation_adjusted_cost_brl NUMERIC(18,4),
  cost_delta_brl NUMERIC(18,4),
  cost_delta_percent NUMERIC(5,2),
  
  -- Demand Impact
  demand_multiplier NUMERIC(5,4),
  demand_delta NUMERIC(18,4),
  demand_delta_percent NUMERIC(5,2),
  
  -- Shock Indicators
  is_fx_shock BOOLEAN DEFAULT false, -- > 5% FX change
  is_inflation_shock BOOLEAN DEFAULT false, -- > 6% annual inflation
  is_currency_devaluation BOOLEAN DEFAULT false,
  economic_stress_index NUMERIC(3,2), -- 0-1 composite
  
  -- Scenario Projections
  scenario_best_case_cost NUMERIC(18,4),
  scenario_base_case_cost NUMERIC(18,4),
  scenario_worst_case_cost NUMERIC(18,4),
  
  -- Metadata
  computed_at TIMESTAMP NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX ix_economic_impact_item_date ON analytics.economic_impact_analysis(item_id, full_date);
CREATE INDEX ix_economic_impact_shocks ON analytics.economic_impact_analysis(is_fx_shock, is_inflation_shock) WHERE is_fx_shock = true OR is_inflation_shock = true;
```

**BFF Endpoint**: `GET /api/v1/features/economic/shocks?item_id={id}&start_date={date}&end_date={date}`

---

### 19. 5G Expansion Impact

**Purpose**: Store 5G rollout impact on equipment demand

```sql
CREATE TABLE analytics.fiveg_expansion_impact (
  impact_id BIGSERIAL PRIMARY KEY,
  item_id INT NOT NULL REFERENCES core.dim_item(item_id),
  site_id INT REFERENCES core.dim_site(site_id),
  region_code TEXT NOT NULL,
  full_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  
  -- 5G Metrics (from dim_5g_expansion)
  coverage_percent NUMERIC(5,2),
  towers_5g_active INTEGER,
  municipalities_5g INTEGER,
  expansion_rate_percent NUMERIC(5,2),
  
  -- Demand Impact
  equipment_demand_multiplier NUMERIC(4,2) DEFAULT 1.0, -- 1.0x - 2.5x
  base_demand NUMERIC(18,4),
  uplifted_demand NUMERIC(18,4),
  demand_uplift NUMERIC(18,4),
  demand_uplift_percent NUMERIC(5,2),
  
  -- Project Timeline
  days_until_rollout INTEGER, -- Days until 5G goes live in region
  is_5g_active BOOLEAN DEFAULT false,
  is_milestone_date BOOLEAN DEFAULT false,
  
  -- Equipment Requirements
  rf_kit_requirement INTEGER, -- Number of RF kits needed
  antenna_requirement INTEGER,
  cable_requirement_meters NUMERIC(10,2),
  
  -- Metadata
  computed_at TIMESTAMP NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX ix_fiveg_impact_item_region_date ON analytics.fiveg_expansion_impact(item_id, region_code, full_date);
CREATE INDEX ix_fiveg_impact_active ON analytics.fiveg_expansion_impact(is_5g_active) WHERE is_5g_active = true;
CREATE INDEX ix_fiveg_impact_rollout ON analytics.fiveg_expansion_impact(days_until_rollout) WHERE days_until_rollout <= 90;
```

**BFF Endpoint**: `GET /api/v1/features/5g/expansion?item_id={id}&region_code={code}&start_date={date}&end_date={date}`

---

### 20. Lead Time Analysis

**Purpose**: Store lead time analysis and supplier performance metrics

```sql
CREATE TABLE analytics.lead_time_analysis (
  analysis_id BIGSERIAL PRIMARY KEY,
  item_id INT NOT NULL REFERENCES core.dim_item(item_id),
  supplier_id INT NOT NULL REFERENCES core.dim_supplier(supplier_id),
  analysis_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  
  -- Lead Time Metrics
  avg_lead_time_days NUMERIC(5,2),
  median_lead_time_days NUMERIC(5,2),
  std_lead_time_days NUMERIC(5,2),
  min_lead_time_days INTEGER,
  max_lead_time_days INTEGER,
  p95_lead_time_days NUMERIC(5,2), -- 95th percentile
  
  -- Supplier Performance
  on_time_delivery_rate NUMERIC(5,2), -- 0-100%
  late_delivery_rate NUMERIC(5,2),
  early_delivery_rate NUMERIC(5,2),
  reliability_score NUMERIC(5,2), -- 0-100
  
  -- Risk Scores
  supplier_risk_score NUMERIC(5,4), -- 0-1 composite risk
  bottleneck_score NUMERIC(5,4), -- How much this supplier is a bottleneck
  variability_risk_score NUMERIC(5,4), -- Risk from lead time variability
  
  -- ETA Forecasts
  forecasted_lead_time_days NUMERIC(5,2),
  forecast_lower_bound_days NUMERIC(5,2),
  forecast_upper_bound_days NUMERIC(5,2),
  forecast_confidence NUMERIC(5,4),
  
  -- Backlog Analysis
  pending_orders_count INTEGER,
  pending_orders_value_brl NUMERIC(18,2),
  avg_days_in_backlog NUMERIC(5,2),
  
  -- Alternative Suppliers
  alternative_supplier_ids INTEGER[], -- Array of alternative supplier IDs
  alternative_lead_times NUMERIC(5,2)[], -- Corresponding lead times
  
  -- Metadata
  computed_at TIMESTAMP NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX ix_lead_time_item_supplier_date ON analytics.lead_time_analysis(item_id, supplier_id, analysis_date);
CREATE INDEX ix_lead_time_risk ON analytics.lead_time_analysis(supplier_risk_score DESC) WHERE supplier_risk_score > 0.7;
CREATE INDEX ix_lead_time_backlog ON analytics.lead_time_analysis(pending_orders_count) WHERE pending_orders_count > 0;
```

**BFF Endpoint**: `GET /api/v1/features/lead-time/analysis?item_id={id}&supplier_id={id}&start_date={date}&end_date={date}`

---

### 21. SLA Risk Analysis

**Purpose**: Store SLA breach risk analysis and mitigation strategies

```sql
CREATE TABLE analytics.sla_risk_analysis (
  risk_id BIGSERIAL PRIMARY KEY,
  item_id INT NOT NULL REFERENCES core.dim_item(item_id),
  site_id INT NOT NULL REFERENCES core.dim_site(site_id),
  analysis_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  
  -- SLA Metrics
  sla_target_percent NUMERIC(5,2), -- Target SLA (e.g., 99.5%)
  current_availability_percent NUMERIC(5,2),
  sla_gap_percent NUMERIC(5,2), -- Gap to target
  
  -- Risk Scores
  breach_risk_score NUMERIC(5,4) NOT NULL, -- 0-1, probability of SLA breach
  stockout_risk_score NUMERIC(5,4), -- Risk of stockout
  lead_time_risk_score NUMERIC(5,4), -- Risk from lead time delays
  composite_sla_risk NUMERIC(5,4), -- Weighted composite
  
  -- Financial Impact
  sla_penalty_per_hour_brl NUMERIC(15,2),
  projected_penalty_cost_brl NUMERIC(18,2), -- If breach occurs
  stockout_cost_brl NUMERIC(18,2),
  total_risk_cost_brl NUMERIC(18,2),
  
  -- Mitigation Recommendations
  recommended_safety_stock NUMERIC(18,4),
  current_safety_stock NUMERIC(18,4),
  safety_stock_gap NUMERIC(18,4),
  recommended_reorder_point NUMERIC(18,4),
  current_reorder_point NUMERIC(18,4),
  
  -- Historical Compliance
  sla_compliance_30d NUMERIC(5,2), -- Compliance rate last 30 days
  sla_compliance_90d NUMERIC(5,2),
  sla_compliance_365d NUMERIC(5,2),
  breach_count_30d INTEGER,
  breach_count_90d INTEGER,
  
  -- Alert Status
  alert_level TEXT CHECK (alert_level IN ('NONE', 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL')) DEFAULT 'NONE',
  is_critical_risk BOOLEAN DEFAULT false,
  
  -- Metadata
  computed_at TIMESTAMP NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX ix_sla_risk_item_site_date ON analytics.sla_risk_analysis(item_id, site_id, analysis_date);
CREATE INDEX ix_sla_risk_breach_score ON analytics.sla_risk_analysis(breach_risk_score DESC) WHERE breach_risk_score > 0.5;
CREATE INDEX ix_sla_risk_critical ON analytics.sla_risk_analysis(is_critical_risk) WHERE is_critical_risk = true;
CREATE INDEX ix_sla_risk_alert ON analytics.sla_risk_analysis(alert_level) WHERE alert_level IN ('HIGH', 'CRITICAL');
```

**BFF Endpoint**: `GET /api/v1/features/sla/risk?item_id={id}&site_id={id}&start_date={date}&end_date={date}`

---

### 22. Hierarchical Aggregation

**Purpose**: Store hierarchical demand aggregations and variance analysis

```sql
CREATE TABLE analytics.hierarchical_aggregation (
  aggregation_id BIGSERIAL PRIMARY KEY,
  aggregation_level TEXT NOT NULL CHECK (aggregation_level IN ('SKU', 'FAMILY', 'CATEGORY', 'SITE', 'REGION')),
  level_key TEXT NOT NULL, -- e.g., 'MATERIAL_ELETRICO' for family level
  full_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  
  -- Aggregation Metrics
  total_demand NUMERIC(18,4),
  avg_demand NUMERIC(18,4),
  demand_variance NUMERIC(18,4),
  demand_std_dev NUMERIC(18,4),
  demand_coefficient_variation NUMERIC(5,4), -- CV = std/mean
  
  -- Forecast Aggregation
  bottom_up_forecast NUMERIC(18,4), -- Sum of child forecasts
  top_down_forecast NUMERIC(18,4), -- Parent forecast allocated down
  reconciled_forecast NUMERIC(18,4), -- Final reconciled forecast
  forecast_variance NUMERIC(18,4), -- Variance between top-down and bottom-up
  
  -- Variance Decomposition
  within_level_variance NUMERIC(18,4), -- Variance within this level
  between_level_variance NUMERIC(18,4), -- Variance between parent and children
  variance_ratio NUMERIC(5,4), -- within / total
  
  -- Parent-Child Relationships
  parent_level TEXT, -- Parent aggregation level
  parent_key TEXT, -- Parent level key
  child_count INTEGER, -- Number of children
  
  -- Metadata
  computed_at TIMESTAMP NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  UNIQUE (aggregation_level, level_key, full_date)
);

CREATE INDEX ix_hierarchical_level_key_date ON analytics.hierarchical_aggregation(aggregation_level, level_key, full_date);
CREATE INDEX ix_hierarchical_parent ON analytics.hierarchical_aggregation(parent_level, parent_key) WHERE parent_level IS NOT NULL;
CREATE INDEX ix_hierarchical_variance ON analytics.hierarchical_aggregation(forecast_variance DESC) WHERE forecast_variance > 0;
```

**BFF Endpoint**: `GET /api/v1/features/hierarchical/rollup?level={level}&key={key}&start_date={date}&end_date={date}`

---

### 23. Feature Importance Analysis

**Purpose**: Store ML feature importance scores and explainability metrics

```sql
CREATE TABLE analytics.feature_importance_analysis (
  importance_id BIGSERIAL PRIMARY KEY,
  model_id INT NOT NULL REFERENCES analytics.model_registry(model_id),
  item_id INT REFERENCES core.dim_item(item_id),
  analysis_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  
  -- Feature Details
  feature_name TEXT NOT NULL,
  feature_category TEXT NOT NULL CHECK (feature_category IN ('TEMPORAL', 'CLIMATE', 'ECONOMIC', '5G', 'LEAD_TIME', 'SLA', 'HIERARCHICAL', 'CATEGORICAL', 'BUSINESS')),
  
  -- Importance Scores
  shap_value NUMERIC(10,6), -- SHAP value (can be negative)
  shap_abs_value NUMERIC(10,6), -- Absolute SHAP value
  permutation_importance NUMERIC(10,6), -- Permutation importance
  feature_importance_rank INTEGER, -- Rank (1 = most important)
  
  -- Categorical Analysis
  categorical_value TEXT, -- For categorical features
  categorical_impact NUMERIC(18,4), -- Impact of this category value
  category_frequency NUMERIC(5,4), -- How often this category appears
  
  -- Interaction Effects
  interaction_features TEXT[], -- Features this interacts with
  interaction_strength NUMERIC(5,4), -- Strength of interaction
  
  -- Metadata
  computed_at TIMESTAMP NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX ix_feature_importance_model_date ON analytics.feature_importance_analysis(model_id, analysis_date);
CREATE INDEX ix_feature_importance_category ON analytics.feature_importance_analysis(feature_category, feature_importance_rank);
CREATE INDEX ix_feature_importance_shap ON analytics.feature_importance_analysis(shap_abs_value DESC);
```

**BFF Endpoint**: `GET /api/v1/features/categorical/importance?model_id={id}&category={category}&limit={n}`

---

### 24. Business Financial Metrics

**Purpose**: Store business-level financial metrics and ROI calculations

```sql
CREATE TABLE analytics.business_financial_metrics (
  metric_id BIGSERIAL PRIMARY KEY,
  aggregation_level TEXT NOT NULL CHECK (aggregation_level IN ('ITEM', 'FAMILY', 'SITE', 'REGION', 'GLOBAL')),
  level_key TEXT, -- NULL for GLOBAL
  metric_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  
  -- Cashflow Metrics
  inventory_value_brl NUMERIC(18,2),
  inventory_cost_brl NUMERIC(18,2),
  working_capital_brl NUMERIC(18,2),
  cashflow_impact_brl NUMERIC(18,2), -- Positive = cash outflow, negative = savings
  
  -- ROI Metrics
  roi_percent NUMERIC(5,2), -- Return on investment %
  payback_period_months NUMERIC(5,2),
  year1_roi NUMERIC(5,2),
  cumulative_savings_brl NUMERIC(18,2),
  capital_savings_percent NUMERIC(5,2),
  
  -- Capital Efficiency
  inventory_turnover NUMERIC(10,4), -- Annual turnover rate
  days_of_inventory NUMERIC(5,2), -- Days of stock on hand
  inventory_velocity NUMERIC(10,4), -- Units per day
  
  -- Cost Metrics
  stockout_cost_brl NUMERIC(18,2),
  holding_cost_brl NUMERIC(18,2),
  ordering_cost_brl NUMERIC(18,2),
  total_cost_brl NUMERIC(18,2),
  
  -- Savings Metrics
  stockout_prevention_savings_brl NUMERIC(18,2),
  sla_penalty_avoidance_brl NUMERIC(18,2),
  optimization_savings_brl NUMERIC(18,2),
  total_savings_brl NUMERIC(18,2),
  
  -- Executive KPIs
  forecast_accuracy_percent NUMERIC(5,2),
  stockout_prevention_rate NUMERIC(5,2),
  sla_compliance_rate NUMERIC(5,2),
  capital_efficiency_score NUMERIC(5,4), -- 0-1 composite
  
  -- Metadata
  computed_at TIMESTAMP NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  UNIQUE (aggregation_level, level_key, metric_date)
);

CREATE INDEX ix_business_financial_level_date ON analytics.business_financial_metrics(aggregation_level, level_key, metric_date);
CREATE INDEX ix_business_financial_roi ON analytics.business_financial_metrics(roi_percent DESC);
CREATE INDEX ix_business_financial_savings ON analytics.business_financial_metrics(total_savings_brl DESC);
```

**BFF Endpoint**: `GET /api/v1/features/business/financial?level={level}&key={key}&start_date={date}&end_date={date}`

---

## 🎯 Main Route Database Tables

### 25. Model Performance Metrics

**Purpose**: Store ensemble model performance metrics and accuracy trends

```sql
CREATE TABLE analytics.model_performance_metrics (
  metric_id BIGSERIAL PRIMARY KEY,
  model_id INT NOT NULL REFERENCES analytics.model_registry(model_id),
  item_id INT REFERENCES core.dim_item(item_id),
  site_id INT REFERENCES core.dim_site(site_id),
  evaluation_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  
  -- Accuracy Metrics
  mape NUMERIC(5,2), -- Mean Absolute Percentage Error
  rmse NUMERIC(18,4), -- Root Mean Squared Error
  mae NUMERIC(18,4), -- Mean Absolute Error
  mse NUMERIC(18,4), -- Mean Squared Error
  
  -- Directional Accuracy
  directional_accuracy_percent NUMERIC(5,2), -- % of correct direction predictions
  forecast_bias NUMERIC(18,4), -- Average forecast error (positive = over-forecast)
  
  -- Confidence Intervals
  coverage_80_percent NUMERIC(5,2), -- % of actuals within 80% CI
  coverage_95_percent NUMERIC(5,2), -- % of actuals within 95% CI
  avg_confidence_interval_width NUMERIC(18,4),
  
  -- Performance Trends
  mape_7d_avg NUMERIC(5,2),
  mape_30d_avg NUMERIC(5,2),
  mape_90d_avg NUMERIC(5,2),
  performance_trend TEXT CHECK (performance_trend IN ('IMPROVING', 'STABLE', 'DEGRADING')),
  
  -- Comparison Metrics
  vs_baseline_mape_delta NUMERIC(5,2), -- Improvement vs baseline
  vs_ensemble_mape_delta NUMERIC(5,2), -- Performance vs ensemble
  
  -- Metadata
  evaluation_window_start DATE,
  evaluation_window_end DATE,
  sample_size INTEGER,
  computed_at TIMESTAMP NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX ix_model_performance_model_date ON analytics.model_performance_metrics(model_id, evaluation_date DESC);
CREATE INDEX ix_model_performance_item_site ON analytics.model_performance_metrics(item_id, site_id) WHERE item_id IS NOT NULL;
CREATE INDEX ix_model_performance_mape ON analytics.model_performance_metrics(mape) WHERE mape IS NOT NULL;
```

**BFF Endpoint**: `GET /api/v1/main/models/performance?model_id={id}&start_date={date}&end_date={date}`

---

### 26. Clustering Analysis

**Purpose**: Store equipment failure clusters and tower performance segments

```sql
CREATE TABLE analytics.clustering_analysis (
  cluster_id BIGSERIAL PRIMARY KEY,
  cluster_type TEXT NOT NULL CHECK (cluster_type IN ('EQUIPMENT_FAILURE', 'TOWER_PERFORMANCE', 'DEMAND_PATTERN', 'SUPPLIER_RISK')),
  cluster_label TEXT NOT NULL, -- e.g., 'Cluster A', 'High Risk', etc.
  analysis_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  
  -- Cluster Characteristics
  cluster_size INTEGER, -- Number of items/sites in cluster
  cluster_centroid JSONB, -- Centroid coordinates/features
  cluster_features JSONB, -- Key features defining this cluster
  
  -- Equipment Failure Clusters
  failure_rate_percent NUMERIC(5,2), -- For equipment clusters
  avg_time_to_failure_days NUMERIC(5,2),
  common_failure_types TEXT[],
  root_cause_analysis TEXT,
  
  -- Tower Performance Clusters
  avg_uptime_percent NUMERIC(5,2), -- For tower clusters
  avg_sla_compliance_percent NUMERIC(5,2),
  performance_score NUMERIC(5,4), -- 0-1 composite score
  
  -- Demand Pattern Clusters
  demand_volatility NUMERIC(5,4),
  seasonality_strength NUMERIC(5,4),
  trend_direction TEXT CHECK (trend_direction IN ('INCREASING', 'STABLE', 'DECREASING')),
  
  -- Cluster Stability
  cluster_stability_score NUMERIC(5,4), -- 0-1, how stable cluster is over time
  silhouette_score NUMERIC(5,4), -- Cluster quality metric
  within_cluster_variance NUMERIC(18,4),
  between_cluster_variance NUMERIC(18,4),
  
  -- Recommendations
  recommended_actions TEXT[],
  risk_level TEXT CHECK (risk_level IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
  
  -- Metadata
  algorithm TEXT, -- 'KMEANS', 'DBSCAN', 'HIERARCHICAL'
  n_clusters INTEGER,
  computed_at TIMESTAMP NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX ix_clustering_type_date ON analytics.clustering_analysis(cluster_type, analysis_date DESC);
CREATE INDEX ix_clustering_label ON analytics.clustering_analysis(cluster_label);
CREATE INDEX ix_clustering_risk ON analytics.clustering_analysis(risk_level) WHERE risk_level IN ('HIGH', 'CRITICAL');
```

**BFF Endpoint**: `GET /api/v1/main/clustering/segments?cluster_type={type}&analysis_date={date}`

---

### 27. Clustering Assignments

**Purpose**: Map items/sites to clusters

```sql
CREATE TABLE analytics.clustering_assignments (
  assignment_id BIGSERIAL PRIMARY KEY,
  cluster_id BIGINT NOT NULL REFERENCES analytics.clustering_analysis(cluster_id),
  entity_type TEXT NOT NULL CHECK (entity_type IN ('ITEM', 'SITE', 'SUPPLIER')),
  entity_id INTEGER NOT NULL, -- item_id, site_id, or supplier_id
  assignment_date DATE NOT NULL REFERENCES core.dim_calendar(full_date),
  
  -- Assignment Confidence
  assignment_confidence NUMERIC(5,4), -- 0-1, how confident the assignment is
  distance_to_centroid NUMERIC(18,4), -- Distance to cluster centroid
  
  -- Metadata
  computed_at TIMESTAMP NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  UNIQUE (cluster_id, entity_type, entity_id, assignment_date)
);

CREATE INDEX ix_clustering_assignments_entity ON analytics.clustering_assignments(entity_type, entity_id, assignment_date);
CREATE INDEX ix_clustering_assignments_cluster ON analytics.clustering_assignments(cluster_id);
```

---

### 28. Prescriptive Recommendations (Enhanced)

**Purpose**: Enhanced prescriptive recommendations with detailed impact analysis

```sql
-- Extends analytics.prescriptive_recommendations with additional fields
ALTER TABLE analytics.prescriptive_recommendations
ADD COLUMN IF NOT EXISTS sla_intervention_type TEXT CHECK (sla_intervention_type IN ('INCREASE_STOCK', 'EXPEDITE_ORDER', 'CHANGE_SUPPLIER', 'PREVENTIVE_MAINTENANCE')),
ADD COLUMN IF NOT EXISTS cashflow_impact_brl NUMERIC(18,2),
ADD COLUMN IF NOT EXISTS cashflow_impact_timing TEXT CHECK (cashflow_impact_timing IN ('IMMEDIATE', 'SHORT_TERM', 'LONG_TERM')),
ADD COLUMN IF NOT EXISTS expected_stockout_prevention_days INTEGER,
ADD COLUMN IF NOT EXISTS expected_sla_uplift_percent NUMERIC(5,2),
ADD COLUMN IF NOT EXISTS risk_reduction_score NUMERIC(5,4), -- 0-1, how much risk is reduced
ADD COLUMN IF NOT EXISTS implementation_complexity TEXT CHECK (implementation_complexity IN ('LOW', 'MEDIUM', 'HIGH')),
ADD COLUMN IF NOT EXISTS estimated_implementation_days INTEGER;

-- Create view for prescriptive dashboard
CREATE OR REPLACE VIEW analytics.prescriptive_dashboard_v AS
SELECT 
    pr.recommendation_id,
    pr.item_id,
    pr.site_id,
    i.name as item_name,
    i.family,
    s.name as site_name,
    pr.recommendation_type,
    pr.priority,
    pr.suggested_quantity,
    pr.expected_impact_brl,
    pr.cashflow_impact_brl,
    pr.expected_stockout_prevention_days,
    pr.expected_sla_uplift_percent,
    pr.status,
    pr.created_at
FROM analytics.prescriptive_recommendations pr
JOIN core.dim_item i ON pr.item_id = i.item_id
JOIN core.dim_site s ON pr.site_id = s.site_id
WHERE pr.status = 'PENDING'
ORDER BY pr.priority DESC, pr.expected_impact_brl DESC;
```

**BFF Endpoint**: `GET /api/v1/main/prescriptive/recommendations?status={status}&priority={priority}&limit={n}`

---

## 🎬 Demo Roadshow Specific Tables

### 29. Scenario Simulation Matrix

**Purpose**: Pre-computed scenario outcomes for demo slider interactions

```sql
CREATE TABLE analytics.scenario_simulation_matrix (
  scenario_id BIGSERIAL PRIMARY KEY,
  scenario_name TEXT NOT NULL,
  
  -- Scenario Parameters
  inventory_budget_multiplier NUMERIC(5,4) DEFAULT 1.0, -- 0.5x - 2.0x
  weather_stress_level NUMERIC(5,4) DEFAULT 0.0, -- 0-1
  currency_shock_percent NUMERIC(5,2) DEFAULT 0.0, -- -20% to +20%
  sla_target_percent NUMERIC(5,2) DEFAULT 99.5,
  
  -- Scenario Outcomes (Pre-computed)
  forecast_accuracy_delta NUMERIC(5,2), -- Change in forecast accuracy %
  stockout_prevention_delta NUMERIC(5,2),
  capital_savings_delta NUMERIC(5,2),
  sla_health_delta NUMERIC(5,4),
  
  -- Financial Impact
  total_cost_impact_brl NUMERIC(18,2),
  savings_impact_brl NUMERIC(18,2),
  roi_impact_percent NUMERIC(5,2),
  
  -- Narrative
  scenario_description TEXT,
  key_insights TEXT[],
  recommended_actions TEXT[],
  
  -- Metadata
  is_demo_scenario BOOLEAN DEFAULT true,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX ix_scenario_simulation_name ON analytics.scenario_simulation_matrix(scenario_name);
CREATE INDEX ix_scenario_simulation_demo ON analytics.scenario_simulation_matrix(is_demo_scenario) WHERE is_demo_scenario = true;
```

**BFF Endpoint**: `GET /api/v1/demo/scenarios?inventory_budget={x}&weather_stress={y}&currency_shock={z}&sla_target={w}`

---

### 30. Alert System

**Purpose**: Comprehensive alert system for critical events

```sql
CREATE TABLE support.alerts (
  alert_id BIGSERIAL PRIMARY KEY,
  alert_type TEXT NOT NULL CHECK (alert_type IN ('STOCKOUT_RISK', 'SLA_BREACH_RISK', 'LEAD_TIME_DELAY', 'SUPPLIER_ISSUE', 'WEATHER_EVENT', 'ECONOMIC_SHOCK', '5G_MILESTONE', 'MODEL_DRIFT', 'DATA_QUALITY')),
  severity TEXT NOT NULL CHECK (severity IN ('INFO', 'WARNING', 'HIGH', 'CRITICAL')),
  
  -- Alert Context
  item_id INT REFERENCES core.dim_item(item_id),
  site_id INT REFERENCES core.dim_site(site_id),
  supplier_id INT REFERENCES core.dim_supplier(supplier_id),
  
  -- Alert Details
  title TEXT NOT NULL,
  message TEXT NOT NULL,
  description TEXT,
  tags TEXT[], -- ['SLA', 'Finance', 'Logística', etc.]
  
  -- Alert Metrics
  risk_score NUMERIC(5,4), -- 0-1
  impact_brl NUMERIC(18,2),
  days_until_event INTEGER, -- Days until predicted event
  
  -- Status
  status TEXT CHECK (status IN ('NEW', 'ACKNOWLEDGED', 'IN_PROGRESS', 'RESOLVED', 'DISMISSED')) DEFAULT 'NEW',
  acknowledged_by INT, -- User ID
  acknowledged_at TIMESTAMP,
  resolved_at TIMESTAMP,
  
  -- Related Entities
  related_recommendation_id BIGINT REFERENCES analytics.prescriptive_recommendations(recommendation_id),
  related_forecast_id BIGINT REFERENCES analytics.forecasts(forecast_id),
  
  -- Metadata
  source TEXT DEFAULT 'ml_pipeline', -- 'ml_pipeline', 'ai_agent', 'human', 'system'
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX ix_alerts_status_severity ON support.alerts(status, severity) WHERE status = 'NEW';
CREATE INDEX ix_alerts_type_date ON support.alerts(alert_type, created_at DESC);
CREATE INDEX ix_alerts_critical ON support.alerts(severity, created_at DESC) WHERE severity IN ('HIGH', 'CRITICAL');
CREATE INDEX ix_alerts_item_site ON support.alerts(item_id, site_id) WHERE item_id IS NOT NULL;
```

**BFF Endpoint**: `GET /api/v1/alerts?status={status}&severity={severity}&limit={n}`

---

### 31. Demo Execution Log

**Purpose**: Track demo interactions for roadshow analytics

```sql
CREATE TABLE support.demo_execution_log (
  log_id BIGSERIAL PRIMARY KEY,
  demo_session_id TEXT NOT NULL,
  demo_date TIMESTAMP NOT NULL,
  
  -- Interaction Details
  interaction_type TEXT NOT NULL CHECK (interaction_type IN ('PAGE_VIEW', 'TAB_SWITCH', 'SCENARIO_SLIDER', 'WIDGET_INTERACTION', 'EXPORT', 'NAVIGATION')),
  route_path TEXT, -- e.g., '/features/climate', '/main/modelos'
  widget_name TEXT, -- e.g., 'ForecastPulse', 'ScenarioSimulator'
  
  -- Interaction Data
  interaction_data JSONB, -- Flexible data structure
  duration_seconds INTEGER, -- Time spent on page/widget
  
  -- Demo Metrics
  story_beat_completed BOOLEAN DEFAULT false,
  kpi_viewed TEXT[], -- KPIs that were viewed
  scenario_tested TEXT[], -- Scenarios that were tested
  
  -- Metadata
  user_agent TEXT,
  ip_address INET,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX ix_demo_log_session ON support.demo_execution_log(demo_session_id, demo_date);
CREATE INDEX ix_demo_log_interaction ON support.demo_execution_log(interaction_type, created_at DESC);
CREATE INDEX ix_demo_log_route ON support.demo_execution_log(route_path, created_at DESC);
```

---

## 🔄 Materialized Views for Performance

### Dashboard Summary MV (Enhanced)

```sql
CREATE MATERIALIZED VIEW analytics.dashboard_summary_mv AS
SELECT 
    d.full_date,
    d.item_id,
    d.site_id,
    d.quantity,
    i.family,
    i.abc_class,
    i.tier_level,
    inv.stock_status,
    inv.days_to_rupture,
    f.yhat as forecast_value,
    f.yhat_lower,
    f.yhat_upper,
    sla.breach_risk_score,
    sla.alert_level as sla_alert_level,
    pr.recommendation_type,
    pr.priority as recommendation_priority
FROM core.fact_demand_daily d
JOIN core.dim_item i ON d.item_id = i.item_id
LEFT JOIN core.fact_inventory_daily inv ON d.item_id = inv.item_id AND d.site_id = inv.site_id AND d.full_date = inv.full_date
LEFT JOIN analytics.forecasts f ON d.item_id = f.item_id AND d.site_id = f.site_id AND d.full_date = f.full_date AND f.horizon_days = 7
LEFT JOIN analytics.sla_risk_analysis sla ON d.item_id = sla.item_id AND d.site_id = sla.site_id AND d.full_date = sla.analysis_date
LEFT JOIN analytics.prescriptive_recommendations pr ON d.item_id = pr.item_id AND d.site_id = pr.site_id AND pr.status = 'PENDING'
WHERE d.full_date >= CURRENT_DATE - INTERVAL '90 days';

CREATE UNIQUE INDEX ON analytics.dashboard_summary_mv (full_date, item_id, site_id);
CREATE INDEX ON analytics.dashboard_summary_mv (family, abc_class);
CREATE INDEX ON analytics.dashboard_summary_mv (stock_status) WHERE stock_status IN ('LOW', 'CRITICAL', 'OUT_OF_STOCK');
CREATE INDEX ON analytics.dashboard_summary_mv (sla_alert_level) WHERE sla_alert_level IN ('HIGH', 'CRITICAL');
```

---

## 📡 Complete BFF API Endpoint Specifications

### Feature Route Endpoints

| Endpoint | Method | Purpose | Response Time Target |
|----------|--------|---------|---------------------|
| `/api/v1/features/temporal/summary` | GET | Temporal pattern analysis | < 150ms |
| `/api/v1/features/climate/impacts` | GET | Climate impact analysis | < 150ms |
| `/api/v1/features/economic/shocks` | GET | Economic impact analysis | < 150ms |
| `/api/v1/features/5g/expansion` | GET | 5G expansion impact | < 150ms |
| `/api/v1/features/lead-time/analysis` | GET | Lead time analysis | < 200ms |
| `/api/v1/features/sla/risk` | GET | SLA risk analysis | < 150ms |
| `/api/v1/features/hierarchical/rollup` | GET | Hierarchical aggregations | < 200ms |
| `/api/v1/features/categorical/importance` | GET | Feature importance | < 150ms |
| `/api/v1/features/business/financial` | GET | Business financial metrics | < 200ms |

### Main Route Endpoints

| Endpoint | Method | Purpose | Response Time Target |
|----------|--------|---------|---------------------|
| `/api/v1/main/models/performance` | GET | Model performance metrics | < 200ms |
| `/api/v1/main/clustering/segments` | GET | Clustering analysis | < 200ms |
| `/api/v1/main/prescriptive/recommendations` | GET | Prescriptive recommendations | < 150ms |

### Demo Route Endpoints

| Endpoint | Method | Purpose | Response Time Target |
|----------|--------|---------|---------------------|
| `/api/v1/demo/scenarios` | GET | Scenario simulation | < 100ms |
| `/api/v1/demo/snapshot` | GET | Complete demo snapshot | < 300ms |

---

## 🎯 Implementation Checklist for Demo Roadshow

### Phase 1: Core Feature Tables (Week 1-2)
- [ ] Create temporal_features_analysis table
- [ ] Create climate_impact_analysis table
- [ ] Create economic_impact_analysis table
- [ ] Create fiveg_expansion_impact table
- [ ] Create lead_time_analysis table
- [ ] Create sla_risk_analysis table
- [ ] Create hierarchical_aggregation table
- [ ] Create feature_importance_analysis table
- [ ] Create business_financial_metrics table

### Phase 2: Main Route Tables (Week 2-3)
- [ ] Create model_performance_metrics table
- [ ] Create clustering_analysis table
- [ ] Create clustering_assignments table
- [ ] Enhance prescriptive_recommendations table

### Phase 3: Demo & Alert Tables (Week 3)
- [ ] Create scenario_simulation_matrix table
- [ ] Create alerts table
- [ ] Create demo_execution_log table

### Phase 4: Materialized Views & Indexes (Week 4)
- [ ] Create dashboard_summary_mv
- [ ] Create all required indexes
- [ ] Set up partition auto-creation
- [ ] Performance tuning

### Phase 5: BFF API Implementation (Week 5-6)
- [ ] Implement all feature route endpoints
- [ ] Implement main route endpoints
- [ ] Implement demo route endpoints
- [ ] Set up caching (Redis)
- [ ] API documentation (OpenAPI)

---

**Last Updated:** 2025-11-12  
**Version:** 2.1.0  
**Status:** ✅ Production-Ready Design with Complete Demo Roadshow Requirements

