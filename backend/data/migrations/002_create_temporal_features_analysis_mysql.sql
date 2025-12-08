-- Temporal Features Analysis Migration (MySQL Version)
-- Requires: core_dim_calendar, core_dim_item, core_dim_site

CREATE TABLE IF NOT EXISTS analytics_temporal_features_analysis (
  analysis_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  item_id INT NOT NULL,
  site_id INT DEFAULT NULL,
  analysis_date DATE NOT NULL,
  
  -- Seasonality Metrics (JSON)
  seasonality_factor_monthly JSON,
  seasonality_factor_weekly JSON,
  seasonality_strength DECIMAL(5,4),
  
  -- Weekday Trends (JSON)
  weekday_avg_demand JSON,
  weekday_volatility JSON,
  weekend_boost_factor DECIMAL(5,4),
  
  -- Forecast Decomposition
  trend_component DECIMAL(18,4),
  seasonal_component DECIMAL(18,4),
  residual_component DECIMAL(18,4),
  decomposition_quality_score DECIMAL(5,4),
  
  -- Lag Features
  lag_7d_avg DECIMAL(18,4),
  lag_30d_avg DECIMAL(18,4),
  lag_90d_avg DECIMAL(18,4),
  rolling_mean_7d DECIMAL(18,4),
  rolling_mean_30d DECIMAL(18,4),
  rolling_std_30d DECIMAL(18,4),
  
  -- Holiday Effects
  holiday_impact_multiplier DECIMAL(5,4),
  carnaval_impact DECIMAL(5,4),
  natal_impact DECIMAL(5,4),
  
  -- Metadata
  computed_at TIMESTAMP NOT NULL,
  model_version VARCHAR(50),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  UNIQUE KEY unique_item_site_date (item_id, site_id, analysis_date),
  KEY ix_temporal_analysis_date (analysis_date),
  KEY ix_temporal_item_site_date (item_id, site_id, analysis_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

