-- Brazilian Calendar Migration (MySQL Version)
-- Requires: core_dim_calendar

CREATE TABLE IF NOT EXISTS analytics_dim_brazilian_calendar (
  calendar_id INT AUTO_INCREMENT PRIMARY KEY,
  full_date DATE NOT NULL UNIQUE,
  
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
  tipo_feriado ENUM('NACIONAL', 'REGIONAL', 'MUNICIPAL') DEFAULT NULL,
  
  -- Impact Metrics
  impact_demanda DECIMAL(5,4) DEFAULT 1.0,
  demand_delta_percent DECIMAL(5,2),
  
  -- Narrative
  narrative TEXT,
  recommended_actions JSON,
  
  -- Metadata
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  
  KEY ix_brazilian_calendar_date (full_date),
  KEY ix_brazilian_calendar_feriado (is_feriado),
  KEY ix_brazilian_calendar_carnaval (is_carnaval),
  KEY ix_brazilian_calendar_chuva (is_chuva_sazonal)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

