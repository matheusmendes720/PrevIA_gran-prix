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
    
    try:
        br_holidays = holidays.Brazil(years=range(start_year, end_year + 1))
    except Exception as e:
        print(f"⚠️ Warning: Could not load holidays library: {e}")
        print("   Continuing without holiday data...")
        br_holidays = {}
    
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
            is_holiday = current_date in br_holidays if br_holidays else False
            holiday_name = br_holidays.get(current_date) if br_holidays else None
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
                try:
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
                except Exception:
                    # MySQL fallback (no schema prefix, different conflict handling)
                    session.execute(
                        text("""
                        INSERT INTO core_dim_calendar (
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
                        ON DUPLICATE KEY UPDATE full_date = full_date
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
            # Try PostgreSQL schema first, fallback to MySQL table name
            try:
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
            except Exception:
                # MySQL fallback
                session.execute(
                    text("""
                    INSERT INTO core_dim_calendar (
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
                    ON DUPLICATE KEY UPDATE full_date = full_date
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

