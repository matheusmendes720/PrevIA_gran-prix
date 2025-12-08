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
            # Get calendar data (try PostgreSQL schema first, fallback to MySQL)
            try:
                result = session.execute(
                    text("SELECT * FROM core.dim_calendar WHERE full_date = :date"),
                    {'date': current_date}
                )
            except Exception:
                result = session.execute(
                    text("SELECT * FROM core_dim_calendar WHERE full_date = :date"),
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
                try:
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
                except Exception:
                    # MySQL fallback
                    session.execute(
                        text("""
                        INSERT INTO analytics_dim_brazilian_calendar (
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
                        ON DUPLICATE KEY UPDATE
                            is_feriado = VALUES(is_feriado),
                            narrative = VALUES(narrative),
                            recommended_actions = VALUES(recommended_actions)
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
            try:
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
            except Exception:
                # MySQL fallback
                session.execute(
                    text("""
                    INSERT INTO analytics_dim_brazilian_calendar (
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
                    ON DUPLICATE KEY UPDATE
                        is_feriado = VALUES(is_feriado),
                        narrative = VALUES(narrative),
                        recommended_actions = VALUES(recommended_actions)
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

