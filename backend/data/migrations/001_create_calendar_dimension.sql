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

