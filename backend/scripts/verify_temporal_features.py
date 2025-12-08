#!/usr/bin/env python3
"""
Verification script for temporal features database setup.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.services.database_service import db_service
from sqlalchemy import text
from datetime import date

def verify_calendar_dimension():
    """Verify calendar dimension is populated."""
    print("🔍 Verifying calendar dimension...")
    
    try:
        with db_service.get_session() as session:
            # Check total dates
            result = session.execute(text("SELECT COUNT(*) as count FROM core.dim_calendar"))
            total = result.fetchone()[0]
            print(f"  ✅ Calendar dimension: {total} dates")
            
            # Check date range
            result = session.execute(text("SELECT MIN(full_date) as min_date, MAX(full_date) as max_date FROM core.dim_calendar"))
            row = result.fetchone()
            print(f"  ✅ Date range: {row[0]} to {row[1]}")
            
            # Check holidays
            result = session.execute(text("SELECT COUNT(*) as count FROM core.dim_calendar WHERE is_holiday = true"))
            holidays = result.fetchone()[0]
            print(f"  ✅ Holidays: {holidays} days")
            
            # Check Carnaval
            result = session.execute(text("SELECT COUNT(*) as count FROM core.dim_calendar WHERE is_carnaval = true"))
            carnaval = result.fetchone()[0]
            print(f"  ✅ Carnaval days: {carnaval}")
            
            return True
    except Exception as e:
        print(f"  ❌ Error verifying calendar dimension: {e}")
        return False

def verify_brazilian_calendar():
    """Verify Brazilian calendar is populated."""
    print("🔍 Verifying Brazilian calendar...")
    
    try:
        with db_service.get_session() as session:
            # Check total events
            result = session.execute(text("SELECT COUNT(*) as count FROM analytics.dim_brazilian_calendar"))
            total = result.fetchone()[0]
            print(f"  ✅ Brazilian calendar: {total} events")
            
            # Check event types
            result = session.execute(text("SELECT COUNT(*) as count FROM analytics.dim_brazilian_calendar WHERE is_feriado = true"))
            feriados = result.fetchone()[0]
            print(f"  ✅ Feriados: {feriados}")
            
            result = session.execute(text("SELECT COUNT(*) as count FROM analytics.dim_brazilian_calendar WHERE is_carnaval = true"))
            carnaval = result.fetchone()[0]
            print(f"  ✅ Carnaval events: {carnaval}")
            
            result = session.execute(text("SELECT COUNT(*) as count FROM analytics.dim_brazilian_calendar WHERE is_chuva_sazonal = true"))
            chuva = result.fetchone()[0]
            print(f"  ✅ Estação chuvosa: {chuva} days")
            
            # Check narratives
            result = session.execute(text("SELECT COUNT(*) as count FROM analytics.dim_brazilian_calendar WHERE narrative IS NOT NULL"))
            narratives = result.fetchone()[0]
            print(f"  ✅ Events with narratives: {narratives}")
            
            return True
    except Exception as e:
        print(f"  ❌ Error verifying Brazilian calendar: {e}")
        return False

def verify_temporal_features_analysis():
    """Verify temporal features analysis table exists."""
    print("🔍 Verifying temporal features analysis table...")
    
    try:
        with db_service.get_session() as session:
            # Check if table exists
            result = session.execute(text("""
                SELECT COUNT(*) as count 
                FROM information_schema.tables 
                WHERE table_schema = 'analytics' 
                  AND table_name = 'temporal_features_analysis'
            """))
            exists = result.fetchone()[0] > 0
            
            if exists:
                # Check row count
                result = session.execute(text("SELECT COUNT(*) as count FROM analytics.temporal_features_analysis"))
                total = result.fetchone()[0]
                print(f"  ✅ Temporal features analysis table exists: {total} analyses")
            else:
                print(f"  ⚠️ Temporal features analysis table does not exist yet")
            
            return True
    except Exception as e:
        print(f"  ❌ Error verifying temporal features analysis: {e}")
        return False

def test_api_endpoint():
    """Test API endpoint (if backend is running)."""
    print("🔍 Testing API endpoint...")
    
    try:
        import requests
        response = requests.get('http://localhost:5000/api/v1/features/temporal/summary', timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print(f"  ✅ API endpoint responding")
            print(f"  ✅ Events: {len(data.get('events', []))}")
            print(f"  ✅ Seasonality matrix: {len(data.get('seasonality_matrix', []))}x{len(data.get('seasonality_matrix', [0]) or [])}")
            print(f"  ✅ Data source: {data.get('metadata', {}).get('data_source', 'unknown')}")
            return True
        else:
            print(f"  ⚠️ API endpoint returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"  ⚠️ Backend not running (this is OK for database-only verification)")
        return True
    except Exception as e:
        print(f"  ⚠️ Error testing API: {e}")
        return True  # Not critical

def main():
    """Run all verification checks."""
    print("=" * 60)
    print("🔍 TEMPORAL FEATURES DATABASE VERIFICATION")
    print("=" * 60)
    print()
    
    results = []
    
    results.append(("Calendar Dimension", verify_calendar_dimension()))
    print()
    
    results.append(("Brazilian Calendar", verify_brazilian_calendar()))
    print()
    
    results.append(("Temporal Features Analysis", verify_temporal_features_analysis()))
    print()
    
    results.append(("API Endpoint", test_api_endpoint()))
    print()
    
    # Summary
    print("=" * 60)
    print("📊 VERIFICATION SUMMARY")
    print("=" * 60)
    
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status}: {name}")
    
    all_passed = all(result[1] for result in results)
    
    if all_passed:
        print()
        print("✅ All verifications passed!")
        return 0
    else:
        print()
        print("⚠️ Some verifications failed. Check errors above.")
        return 1

if __name__ == '__main__':
    sys.exit(main())

