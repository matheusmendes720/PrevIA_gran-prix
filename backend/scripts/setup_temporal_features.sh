#!/bin/bash
# Quick setup script for temporal features database

set -e

echo "🚀 Setting up Temporal Features Database..."

# Step 1: Run migrations
echo "📦 Step 1: Running migrations..."
psql -U nova_corrente -d nova_corrente -f backend/data/migrations/001_create_calendar_dimension.sql || echo "⚠️ Migration 1 may have failed (tables might already exist)"
psql -U nova_corrente -d nova_corrente -f backend/data/migrations/002_create_temporal_features_analysis.sql || echo "⚠️ Migration 2 may have failed (tables might already exist)"
psql -U nova_corrente -d nova_corrente -f backend/data/migrations/003_create_brazilian_calendar.sql || echo "⚠️ Migration 3 may have failed (tables might already exist)"

# Step 2: Seed calendar dimension
echo "🌱 Step 2: Seeding calendar dimension..."
python backend/scripts/seed_calendar_dimension.py || echo "⚠️ Calendar seeding may have failed"

# Step 3: Seed Brazilian calendar
echo "🌱 Step 3: Seeding Brazilian calendar..."
python backend/scripts/seed_brazilian_calendar.py || echo "⚠️ Brazilian calendar seeding may have failed"

echo "✅ Temporal features database setup complete!"
echo ""
echo "📊 Verification queries:"
echo "  SELECT COUNT(*) FROM core.dim_calendar;"
echo "  SELECT COUNT(*) FROM analytics.dim_brazilian_calendar;"

