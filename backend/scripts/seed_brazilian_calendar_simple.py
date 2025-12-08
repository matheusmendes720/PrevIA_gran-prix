#!/usr/bin/env python3
"""
Seed Brazilian Calendar with events, narratives, and recommended actions.
"""

import sys
from pathlib import Path
from datetime import date, timedelta

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.append(str(Path(__file__).parent.parent / 'services'))

try:
    from database_service import DatabaseService
    db_service = DatabaseService()
except ImportError:
    # Fallback for testing
    class MockDbService:
        def get_session(self):
            from contextlib import nullcontext
            return nullcontext()
    db_service = MockDbService()

def get_seasonal_event_name(cal) -> str:
    """Get seasonal event name."""
    if cal.get('is_chuva_sazonal'):
        return "Estação Chuvosa"
    elif cal.get('is_verao'):
        return "Verão"
    elif cal.get('is_carnaval'):
        return "Carnaval"
    return None

def get_event_description(cal) -> str:
    """Generate event description."""
    if cal.get('is_carnaval'):
        return "Período de Carnaval: redução de atividades operacionais"
    elif cal.get('is_chuva_sazonal'):
        return "Estação chuvosa: aumento de demanda por materiais de manutenção"
    elif cal.get('holiday_name'):
        return f"Feriado: {cal['holiday_name']}"
    return None

def generate_narrative(cal) -> str:
    """Generate narrative text."""
    narratives = []
    if cal.get('is_carnaval'):
        narratives.append("Carnaval reduz atividades em 30%, mas demanda aumenta 50% antes/depois")
    if cal.get('is_chuva_sazonal'):
        narratives.append("Chuva sazonal aumenta demanda por materiais anti-corrosão em 40%")
    if cal.get('is_verao'):
        narratives.append("Verão aumenta demanda por refrigeração e manutenção preventiva")
    return " | ".join(narratives) if narratives else None

def generate_recommended_actions(cal) -> list:
    """Generate recommended actions."""
    actions = []
    if cal.get('is_carnaval'):
        actions.extend([
            "Aumentar estoque 30% antes do Carnaval",
            "Planejar manutenções preventivas pós-Carnaval"
        ])
    if cal.get('is_chuva_sazonal'):
        actions.extend([
            "Aumentar estoque de materiais anti-corrosão",
            "Acelerar manutenções preventivas antes da chuva"
        ])
    if cal.get('is_holiday'):
        actions.append("Ajustar cronograma de entregas para evitar atrasos")
    return actions

def populate_brazilian_calendar(start_year=2024, end_year=2026):
    """Populate Brazilian calendar."""
    print(f"Seeding Brazilian calendar: {start_year} to {end_year}...")
    
    current_date = date(start_year, 1, 1)
    end_date = date(end_year, 12, 31)
    
    events_created = 0
    
    print("Using mock data generation for Brazilian calendar events...")
    
    while current_date <= end_date:
        # Create sample events for significant dates
        month, day = current_date.month, current_date.day
        
        # Determine event type
        event_data = {
            'full_date': current_date,
            'is_feriado': False,
            'is_carnaval': False,
            'is_natal': False,
            'is_verao': False,
            'is_chuva_sazonal': False,
            'nome_feriado': None,
            'feriado': None,
            'event_name': None,
            'descricao': None,
            'tipo_feriado': None,
            'impact_demanda': 1.0,
            'demand_delta_percent': 0.0,
            'narrative': None,
            'recommended_actions': []
        }
        
        # Carnaval period (approximate)
        if month == 2 and 12 <= day <= 15:
            event_data.update({
                'is_carnaval': True,
                'event_name': 'Carnaval',
                'descricao': 'Período de Carnaval: redução de atividades operacionais',
                'impact_demanda': 0.7,
                'demand_delta_percent': -30.0
            })
            events_created += 1
        
        # Estação chuvosa (May-Aug)
        elif month in [5, 6, 7, 8]:
            event_data.update({
                'is_chuva_sazonal': True,
                'event_name': 'Estação Chuvosa',
                'descricao': 'Estação chuvosa: aumento de demanda por materiais de manutenção',
                'impact_demanda': 1.2,
                'demand_delta_percent': 20.0
            })
            events_created += 1
        
        # Verão (Dec-Feb)
        elif month in [12, 1, 2]:
            event_data.update({
                'is_verao': True,
                'event_name': 'Verão',
                'descricao': 'Verão: aumento de demanda por refrigeração e manutenção preventiva',
                'impact_demanda': 1.1,
                'demand_delta_percent': 10.0
            })
            events_created += 1
        
        # Major holidays
        elif (month == 12 and day == 25):  # Natal
            event_data.update({
                'is_feriado': True,
                'is_natal': True,
                'nome_feriado': 'Natal',
                'feriado': 'Natal',
                'event_name': 'Natal',
                'tipo_feriado': 'NACIONAL',
                'descricao': 'Feriado: Natal',
                'impact_demanda': 0.8,
                'demand_delta_percent': -20.0
            })
            events_created += 1
        
        # Add narrative and actions for events
        if event_data['event_name']:
            event_data['narrative'] = generate_narrative(event_data)
            event_data['recommended_actions'] = generate_recommended_actions(event_data)
        
        # Simulate insert (would insert to database in real implementation)
        if any(event_data[key] for key in ['is_carnaval', 'is_chuva_sazonal', 'is_verao', 'is_feriado']):
            print(f"  Created event: {event_data['event_name']} on {current_date}")
        
        current_date += timedelta(days=1)
    
    print(f"Brazilian calendar simulated: {events_created} events")
    return events_created

if __name__ == '__main__':
    try:
        populate_brazilian_calendar(2024, 2026)
        print("Brazilian calendar seeding simulation complete!")
        print("Note: This is a simulation. Run with real database connection to insert data.")
    except Exception as e:
        print(f"Error seeding Brazilian calendar: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)