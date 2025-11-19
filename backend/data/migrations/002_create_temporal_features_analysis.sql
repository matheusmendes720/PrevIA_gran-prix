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

