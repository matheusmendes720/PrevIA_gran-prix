# Lead Time and SLA - ML Metrics Report

**Generated:** 2025-11-25 14:08:23  
**Project:** Nova Corrente - Grand Prix SENAI  
**Total Datasets Analyzed:** 35

---

## Executive Summary

This report extracts and analyzes ML metrics from Lead Time and Service Level Agreement (SLA) data across all ML Market Intelligence pipeline phases.

---

## Lead Time Statistics

### Basic Statistics

- **Mean Lead Time:** 13.14 days
- **Median Lead Time:** 14.00 days
- **Standard Deviation:** 2.46 days
- **Minimum:** 6 days
- **Maximum:** 14 days

### Percentiles

- **25th Percentile (P25):** 14.00 days
- **75th Percentile (P75):** 14.00 days
- **95th Percentile (P95):** 14.00 days

### Variability Analysis

- **Coefficient of Variation:** 0.188
- **Variability Category:** Medium
- **Range:** 8.37 days
- **Interquartile Range (IQR):** 0.00 days

---

## Service Level Agreement (SLA) Statistics

### Basic Statistics

- **Mean Service Level:** 95.00%
- **Median Service Level:** 95.00%
- **Standard Deviation:** 0.00%
- **Minimum:** 95.00%
- **Maximum:** 95.00%

### SLA Compliance

- **Target SLA:** 95%
- **Datasets Meeting SLA:** 35/35
- **Compliance Rate:** 100.00%
- **Average SLA:** 95.00%

---

## Correlation Analysis

### Lead Time vs Forecast Accuracy (MAPE)

- **Correlation:** 0.0000
- **Interpretation:** No correlation between lead time and forecast accuracy

### Lead Time vs Safety Stock

- **Correlation:** 0.0000
- **Interpretation:** No correlation - Longer lead times may reduce higher safety stock

### Service Level vs Safety Stock

- **Correlation:** 0.0000
- **Interpretation:** No correlation - Higher service levels may reduce higher safety stock

---

## Impact Analysis

### Safety Stock by Lead Time Range

| Lead Time Range | Average Safety Stock | Dataset Count |
|----------------|---------------------|---------------|
| 0-7 days | nan | 1 |
| 8-14 days | 239.06 | 34 |


### Reorder Point by Lead Time Range

| Lead Time Range | Average Reorder Point | Dataset Count |
|----------------|---------------------|---------------|
| 0-7 days | nan | 1 |
| 8-14 days | 1494.01 | 34 |


---

## Performance by SLA Category

| SLA Category | Average MAPE (%) | Dataset Count |
|--------------|------------------|---------------|
| 90-95% | 12.79 | 35 |


---

## Key Insights

- **Moderate Lead Times:** Average lead time of 13.1 days is within typical range
- **Moderate Variability:** Coefficient of variation of 0.188 indicates manageable lead time variability
- **Strong SLA Compliance:** 100.0% of datasets meet the 95% SLA target, indicating good service level management

---

## Recommendations

1. Continue monitoring lead time and SLA metrics for trends
2. Consider lead time reduction initiatives for cost savings
3. Optimize safety stock levels based on lead time and service level targets

---

## Dataset-Level Metrics

| Dataset | Phase | Lead Time (days) | Service Level (%) | Safety Stock | MAPE (%) |
|---------|-------|------------------|-------------------|--------------|----------|
| brazilian_demand_factors | phase_3 | 14 | 95.00 | 2.60 | 10.55 |
| brazilian_fiber_structured | phase_3 | 14 | 95.00 | 67.90 | 0.00 |
| brazilian_iot_structured | phase_3 | 14 | 95.00 | 99.06 | 2.86 |
| brazilian_operators_structured | phase_3 | 14 | 95.00 | 176.75 | 1.54 |
| kaggle_cloud_supply_chain | phase_3 | 14 | 95.00 | 148.69 | 9.48 |
| kaggle_logistics_warehouse | phase_3 | 14 | 95.00 | 64.59 | 12.42 |
| kaggle_telecom_network | phase_3 | 14 | 95.00 | 1526.50 | nan |
| test_dataset | phase_3 | 14 | 95.00 | 23.48 | 35.67 |
| zenodo_milan_telecom | phase_3 | 14 | 95.00 | 41.99 | 29.79 |
| brazilian_demand_factors | phase_3 | 14 | 95.00 | 2.60 | 10.55 |
| brazilian_fiber_structured | phase_3 | 14 | 95.00 | 67.90 | 0.00 |
| brazilian_iot_structured | phase_3 | 14 | 95.00 | 99.06 | 2.86 |
| brazilian_operators_structured | phase_3 | 14 | 95.00 | 176.75 | 1.54 |
| kaggle_cloud_supply_chain | phase_3 | 14 | 95.00 | 148.69 | 9.48 |
| kaggle_logistics_warehouse | phase_3 | 14 | 95.00 | 64.59 | 12.42 |
| kaggle_telecom_network | phase_3 | 14 | 95.00 | 1526.50 | nan |
| test_dataset | phase_3 | 14 | 95.00 | 23.48 | 35.67 |
| zenodo_milan_telecom | phase_3 | 14 | 95.00 | 41.99 | 29.79 |
| brazilian_demand_factors_actual | phase_1_mvp | 14 | 95.00 | nan | nan |
| brazilian_operators_structured_actual | phase_1_mvp | 14 | 95.00 | nan | nan |
| github_network_fault_actual | phase_1_mvp | 14 | 95.00 | nan | nan |
| kaggle_daily_demand_actual | phase_1_mvp | 14 | 95.00 | nan | nan |
| kaggle_equipment_failure_actual | phase_1_mvp | 14 | 95.00 | nan | nan |
| kaggle_smart_logistics_actual | phase_1_mvp | 14 | 95.00 | nan | nan |
| unified_dataset_with_factors_actual | phase_1_mvp | 14 | 95.00 | nan | nan |
| zenodo_broadband_brazil_actual | phase_1_mvp | 14 | 95.00 | nan | nan |
| brazilian_fiber_structured_actual | phase_2_expansion | 14 | 95.00 | nan | nan |
| brazilian_iot_structured_actual | phase_2_expansion | 14 | 95.00 | nan | nan |
| kaggle_cloud_supply_chain_actual | phase_2_expansion | 8 | 95.00 | nan | nan |
| kaggle_logistics_warehouse_actual | phase_2_expansion | 6 | 95.00 | nan | nan |
| kaggle_retail_inventory_actual | phase_2_expansion | 14 | 95.00 | nan | nan |
| kaggle_supply_chain_actual | phase_2_expansion | 14 | 95.00 | nan | nan |
| kaggle_telecom_network_actual | phase_2_expansion | 14 | 95.00 | nan | nan |
| olist_ecommerce_actual | phase_2_expansion | 14 | 95.00 | nan | nan |
| zenodo_milan_telecom_actual | phase_2_expansion | 14 | 95.00 | nan | nan |


---

**Report Generated:** 2025-11-25 14:08:23  
**Generated by:** Lead Time and SLA ML Metrics Extractor
