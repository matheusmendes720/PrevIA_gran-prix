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

