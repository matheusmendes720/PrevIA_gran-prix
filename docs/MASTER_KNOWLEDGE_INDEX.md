# 🗄️ MASTER KNOWLEDGE INDEX: NOVA CORRENTE HYBRID RAG ARCHITECTURE

> **Purpose:** This document serves as the canonical index for all embeddable knowledge sources in the Nova Corrente "Gran Prix" project. It is designed to power a **Hierarchical Hybrid RAG** system in Langbase, enabling fine-grained context retrieval based on user intent and query specificity.

---

## 📊 1. LOCAL CLIENT CASE WISDOM (TIER 1 - HIGHEST PRIORITY)

These are **Nova Corrente specific** datasets and documents. They should be prioritized in embedding and retrieval for any local/client-specific query.

### 🏷️ `dadosSuprimentos.xlsx` (Implicit via Technical Note)

*Source: `docs/proj/dadosSuprimentos.xlsx` -> `docs/mathematics/NOVA_CORRENTE_ML_TECHNICAL_NOTE.md`*

- **Records:** 4,188 requisitions
- **Unique Items:** 872
- **Material Families:** 20
- **Sites (Depósitos):** 191
- **Suppliers:** 468
- **Date Range:** 2024-10-09 to 2025-10-24 (380 days)
- **Lead Time Stats:**
  - Mean: 12.47 days
  - Median: 6 days
  - Std Dev: 17.49 days

### 🏷️ `processing_summary.json`

*Source: `data/outputs/nova_corrente/processing_summary.json`*

- **Top 5 Families (by Importance Score):**
    1. **MATERIAL ELETRICO:** 821 freq, 156 items, Score: 0.89
    2. **FERRO E AÇO:** 483 freq, 139 items, Score: 0.81
    3. **MATERIAL CIVIL:** 420 freq, 102 items, Score: 0.47
    4. **FERRAMENTAS E EQUIPAMENTOS:** 331 freq, 93 items, Score: 0.39
    5. **EPI:** 484 freq, 51 items, Score: 0.39

### 🏷️ `enrichment_summary.json`

*Source: `data/outputs/nova_corrente/enrichment_summary.json`*

- **Total ML Features:** 71
- **External Features Added:** 28 (Climate, Economic, SLA, 5G)
- **⚠️ CRITICAL DATA QUALITY ISSUE:**
  - Most external features have **96%+ missing data**.
  - This limits XGBoost/ARIMA effectiveness.
  - *Agent should warn user about this when discussing forecast accuracy.*

### 🏷️ `NOVA_CORRENTE_ML_TECHNICAL_NOTE.md`

*Source: `docs/mathematics/NOVA_CORRENTE_ML_TECHNICAL_NOTE.md`*

- **Type:** Mathematical/Technical Deep Dive
- **Key Content:**
  - Formal MAPE formula.
  - Feature Engineering (Temporal Encoding, Rolling Demand).
  - ARIMA/XGBoost model definitions.
  - Croston's Method recommendation for intermittent demand.

---

## 📈 2. MARKET INTELLIGENCE REPORTS (TIER 2)

These reports provide **industry and domain knowledge** that supplements the local case.

| Report File | Type | Key Metrics | Priority |
|-------------|------|-------------|----------|
| `telecom_data_story_20251125.md` | Data Story | MAPE 26.39%, Heroes: Zenodo Broadband | HIGH |
| `supply_chain_data_story_20251125.md` | Data Story | MAPE 44.70%, Challenging | MEDIUM |
| `executive_summary_report.md` | Summary | 30 Datasets, 14 Forecasts, 46.7% Success | HIGH |
| `business_impact_report.md` | Financial | ROI -104%, $50k Impl Cost | HIGH |
| `alerts_report_20251125_101552.md` | Monitoring | 31 Alerts, 5 Critical | CRITICAL |
| `technical_performance_report.md` | Technical | MAPE/R² by Model | MEDIUM |
| `model_benchmarking_report_20251125.md` | Benchmarking | ARIMA vs Prophet | LOW |

---

## 🌐 3. EXTERNAL FACTORS DATA (TIER 3)

These JSON files provide **contextual signals** (economic, climate, regulatory). Useful for explaining *why* demand changed.

| Data Source | Path | Update Frequency | Key Variables |
|-------------|------|------------------|---------------|
| **BACEN PTAX (USD)** | `landing/external_factors-raw/macro/bacen/ptax/usd/` | Daily | Exchange Rate |
| **IBGE IPCA (Inflation)** | `landing/external_factors-raw/macro/ibge/ipca/` | Monthly | Inflation Rate |
| **OpenWeather (Salvador)** | `landing/external_factors-raw/openweather/salvador_ba/` | Daily | Temp, Rain, Humidity |
| **World Bank GDP** | `landing/external_factors-raw/global/worldbank/gdp_growth_pct/` | Annual | GDP Growth |

---

## 🏗️ 4. EMBEDDING STRATEGY (Langbase RAG)

### Hierarchy for Retrieval

1. **Local Case Query** (e.g., "How is Material Elétrico performing?")
    → Priority: TIER 1 (processing_summary, enrichment_summary)
2. **Industry Benchmark Query** (e.g., "What is a good MAPE for Telecom?")
    → Priority: TIER 2 (telecom_data_story, technical_performance_report)
3. **Contextual Factor Query** (e.g., "How does inflation affect demand?")
    → Priority: TIER 3 (external_factors JSON)

### Fine-Grained Tagging

- **`[LOCAL]`**: Nova Corrente specific files.
- **`[INDUSTRY]`**: Market intelligence and benchmarks.
- **`[CONTEXT]`**: External economic/climate factors.
- **`[CRITICAL]`**: Alerts and failing model warnings.

---

## 📁 5. FILE CATALOG FOR EMBEDDING

### Markdown Files (54 total)

```
# High Priority (Embed First)
data/ml_market_intelligence/data_storytelling/telecom_data_story_20251125.md
data/ml_market_intelligence/data_storytelling/supply_chain_data_story_20251125.md
data/ml_market_intelligence/custom_reports/comprehensive_manual_reports/executive_summary_report.md
data/ml_market_intelligence/custom_reports/comprehensive_manual_reports/business_impact_report.md
data/ml_market_intelligence/alerts/alerts_report_20251125_101552.md
docs/mathematics/NOVA_CORRENTE_ML_TECHNICAL_NOTE.md

# Medium Priority
data/ml_market_intelligence/custom_reports/comprehensive_manual_reports/technical_performance_report.md
data/ml_market_intelligence/custom_reports/comprehensive_manual_reports/phase_analysis_report.md
data/ml_market_intelligence/benchmarking/model_benchmarking_report_20251125.md
data/ml_market_intelligence/business_metrics/business_metrics_report_20251125.md
data/ml_market_intelligence/custom_reports/deep_analysis/cross-phase_comprehensive_analysis_20251125.md
data/ml_market_intelligence/custom_reports/LEAD_TIME_SLA_ML_METRICS_MASTER_SUMMARY.md
data/outputs/nova_corrente/comprehensive_prescriptive_20251111_135842.json

# Low Priority (Reference)
data/ml_market_intelligence/COMPREHENSIVE_INDEX.md
data/PROJECT_DATA_OVERVIEW.md
```

### JSON Files (58 total)

```
# Critical Local Data (Embed)
data/outputs/nova_corrente/processing_summary.json
data/outputs/nova_corrente/enrichment_summary.json
data/outputs/nova_corrente/model_training_summary.json
data/outputs/nova_corrente/comprehensive_prescriptive_20251111_135842.json

# Contextual Signals (Index Only)
data/landing/external_factors-raw/macro/bacen/ptax/usd/*
data/landing/external_factors-raw/macro/ibge/ipca/*
data/landing/external_factors-raw/openweather/salvador_ba/*
```

---
**END OF INDEX**
