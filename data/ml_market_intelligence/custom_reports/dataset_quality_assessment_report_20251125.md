# Dataset Quality Assessment Report

**Author:** ML Market Intelligence - Data Quality Team  
**Version:** 1.0  
**Date:** 2025-11-25T04:05:03.744078

---

## 1. Dataset Quality Assessment


This report provides a comprehensive quality assessment of all datasets processed in the ML Market
Intelligence pipeline. Quality is measured based on successful processing, model performance, and
data completeness.

**Quality Scoring:**
- Successful Processing: 50 points
- ARIMA Model Success: 30 points
- Inventory Calculations: 20 points
- Total: 100 points
            

## 2. Quality Assessment Results

| Dataset | Status | Quality Score | Data Rows | Notes |
| --- | --- | --- | --- | --- |
| brazilian_demand_factors | SUCCESS | 100/100 | 2192 | Successfully processed, ARIMA model successful, Inventory calculations available |
| brazilian_fiber_structured | SUCCESS | 100/100 | 100 | Successfully processed, ARIMA model successful, Inventory calculations available |
| brazilian_iot_structured | SUCCESS | 100/100 | 60 | Successfully processed, ARIMA model successful, Inventory calculations available |
| brazilian_operators_structured | SUCCESS | 100/100 | 288 | Successfully processed, ARIMA model successful, Inventory calculations available |
| github_network_fault | SKIPPED | 20/100 | N/A | Inventory calculations available |
| kaggle_cloud_supply_chain | SUCCESS | 100/100 | 1530 | Successfully processed, ARIMA model successful, Inventory calculations available |
| kaggle_daily_demand | SKIPPED | 20/100 | N/A | Inventory calculations available |
| kaggle_equipment_failure | SKIPPED | 20/100 | N/A | Inventory calculations available |
| kaggle_logistics_warehouse | SUCCESS | 100/100 | 3204 | Successfully processed, ARIMA model successful, Inventory calculations available |
| kaggle_retail_inventory | SKIPPED | 20/100 | N/A | Inventory calculations available |
| kaggle_smart_logistics | SKIPPED | 20/100 | N/A | Inventory calculations available |
| kaggle_supply_chain | SKIPPED | 20/100 | N/A | Inventory calculations available |
| kaggle_telecom_network | SUCCESS | 70/100 | 3605 | Successfully processed, Inventory calculations available |
| olist_ecommerce | SKIPPED | 20/100 | N/A | Inventory calculations available |
| test_dataset | SUCCESS | 100/100 | 730 | Successfully processed, ARIMA model successful, Inventory calculations available |
| zenodo_broadband_brazil | SKIPPED | 20/100 | N/A | Inventory calculations available |
| zenodo_milan_telecom | SUCCESS | 100/100 | 115880 | Successfully processed, ARIMA model successful, Inventory calculations available |


## 3. Quality Distribution


### Quality Categories

- **High Quality (80-100 points):** 8 datasets
- **Medium Quality (50-79 points):** 1 datasets
- **Low Quality (< 50 points):** 8 datasets
            

## 4. Recommendations

- Focus on improving datasets with quality scores < 50
- Investigate and fix issues with failed datasets
- Enhance data preprocessing for better model performance
- Implement data quality monitoring for ongoing datasets

