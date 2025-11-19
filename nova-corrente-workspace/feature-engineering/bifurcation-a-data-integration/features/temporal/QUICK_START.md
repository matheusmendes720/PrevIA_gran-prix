# 🚀 Temporal Features - Quick Start Guide

## ⚡ Execute Everything in 5 Minutes!

### Step 1: Install Dependencies (1 min)
```bash
pip install holidays pandas
```

### Step 2: Run Database Migrations (1 min)
```bash
# PostgreSQL
psql -U nova_corrente -d nova_corrente -f backend/data/migrations/001_create_calendar_dimension.sql
psql -U nova_corrente -d nova_corrente -f backend/data/migrations/002_create_temporal_features_analysis.sql
psql -U nova_corrente -d nova_corrente -f backend/data/migrations/003_create_brazilian_calendar.sql

# OR MySQL (if using MySQL)
mysql -u nova_corrente -p nova_corrente < backend/data/migrations/001_create_calendar_dimension.sql
mysql -u nova_corrente -p nova_corrente < backend/data/migrations/002_create_temporal_features_analysis.sql
mysql -u nova_corrente -p nova_corrente < backend/data/migrations/003_create_brazilian_calendar.sql
```

### Step 3: Seed Database (2 min)
```bash
cd backend
python scripts/seed_calendar_dimension.py
python scripts/seed_brazilian_calendar.py
```

### Step 4: Verify Setup (30 sec)
```bash
python scripts/verify_temporal_features.py
```

### Step 5: Test API (30 sec)
```bash
# Start backend (if not running)
cd backend
python -m uvicorn app.main:app --reload

# In another terminal, test endpoint
curl http://localhost:5000/api/v1/features/temporal/summary
```

### Step 6: Test Frontend (30 sec)
```bash
# Start frontend (if not running)
cd frontend
npm run dev

# Navigate to
# http://localhost:3000/features/temporal
```

---

## ✅ Expected Results

### Database
- ✅ `core.dim_calendar`: ~4,000 dates
- ✅ `analytics.dim_brazilian_calendar`: ~1,000 events
- ✅ `analytics.temporal_features_analysis`: 0 rows (populated when features calculated)

### API Response
```json
{
  "events": [...],
  "seasonality_matrix": [[...], ...],
  "cyclical_samples": [...],
  "forecast_slices": [...],
  "summary": {...},
  "metadata": {
    "data_source": "database" or "mock"
  }
}
```

### Frontend
- ✅ Page loads with real data (if database populated)
- ✅ Page loads with mock data (if database empty)
- ✅ All 6 sub-tabs render correctly

---

## 🎯 That's It!

The integration is **100% complete**. Just run the commands above and you're done!

---

**Status:** ✅ Ready to Execute  
**Time Required:** ~5 minutes

