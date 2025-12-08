# Phase 1: MVP - Deep Statistical Analysis

> **📊 Enhanced Report** - This report has been enhanced with integrated visualizations for better data storytelling.
> **Enhanced:** 2025-11-25 12:06:11


**Author:** ML Market Intelligence - Deep Analysis Team  
**Version:** 1.0  
**Date:** 2025-11-25T12:04:42.727518

---

## 1. Phase 1: MVP - Deep Statistical Analysis


**Analysis Date:** 2025-11-25 12:04:42  
**Datasets Analyzed:** 8  
**Success Rate:** 1.0%

### Executive Summary

Phase 1 represents the MVP (Minimum Viable Product) phase, processing critical datasets with basic feature engineering and ARIMA forecasting. This deep analysis provides comprehensive statistical insights into model performance, forecast accuracy, and inventory optimization metrics.

### Performance Metrics Overview

#### MAPE (Mean Absolute Percentage Error) Analysis


| Statistic | Value |
| --- | --- |
| Count | 5 |
| Mean | 12.96 % |
| Median | 17.88 % |
| Std Dev | 7.95 % |
| Min | 0.00 % |
| Max | 18.31 % |
| Q25 | 10.55 % |
| Q75 | 18.05 % |
| IQR | 7.50 % |
| Skewness | -0.995 |
| Kurtosis | -0.624 |
| CV | 0.613 |
| Outliers | 0 (0.0%) |
        

**Interpretation:**
- Good average forecast accuracy
- High variability across datasets (CV: 0.61)
- 0 outliers detected (0.0% of datasets)

#### R² (Coefficient of Determination) Analysis


| Statistic | Value |
| --- | --- |
| Count | 5 |
| Mean | -1.13  |
| Median | -0.03  |
| Std Dev | 2.52  |
| Min | -5.43  |
| Max | 1.00  |
| Q25 | -1.16  |
| Q75 | -0.01  |
| IQR | 1.14  |
| Skewness | -1.172 |
| Kurtosis | -0.178 |
| CV | -2.243 |
| Outliers | 1 (20.0%) |
        

**Interpretation:**
- Needs Improvement model fit quality
- R² values deviate from normal distribution

#### Reorder Point Analysis


| Statistic | Value |
| --- | --- |
| Count | 8 |
| Mean | 3216.64 units |
| Median | 107.51 units |
| Std Dev | 6699.07 units |
| Min | 0.00 units |
| Max | 19246.78 units |
| Q25 | 0.00 units |
| Q75 | 2215.42 units |
| IQR | 2215.42 units |
| Skewness | 2.010 |
| Kurtosis | 2.396 |
| CV | 2.083 |
| Outliers | 1 (12.5%) |
        

**Business Impact:**
- Average reorder point: 3216.64 units
- Range: 0.00 to 19246.78 units
- IQR: 2215.42 units (middle 50% of datasets)

### Distribution Analysis

#

## 📊 Integrated Visualizations

*The following visualizations provide visual context to the analysis above.*

### Cross Phase Comparison

![Cross Phase Comparison](data\ml_market_intelligence\custom_reports\deep_analysis\visualizations\cross_phase_comparison.png)

*Cross-phase comparison showing performance differences between pipeline phases.*

### Phase 1 Correlation Heatmap

![Phase 1 Correlation Heatmap](data\ml_market_intelligence\custom_reports\deep_analysis\visualizations\phase_1_correlation_heatmap.png)

*Correlation matrix showing relationships between different performance metrics.*

### Phase 1 Mape Distribution

![Phase 1 Mape Distribution](data\ml_market_intelligence\custom_reports\deep_analysis\visualizations\phase_1_mape_distribution.png)

*Distribution of Mean Absolute Percentage Error showing forecast accuracy across datasets.*

### Phase 1 R2 Distribution

![Phase 1 R2 Distribution](data\ml_market_intelligence\custom_reports\deep_analysis\visualizations\phase_1_r2_distribution.png)

*Distribution of R² scores indicating model fit quality.*

### Phase 2 Correlation Heatmap

![Phase 2 Correlation Heatmap](data\ml_market_intelligence\custom_reports\deep_analysis\visualizations\phase_2_correlation_heatmap.png)

*Correlation matrix showing relationships between different performance metrics.*

## Visualizations

![Visualization](data\ml_market_intelligence\custom_reports\deep_analysis\visualizations\phase_1_mape_distribution.png)

![Visualization](data\ml_market_intelligence\custom_reports\deep_analysis\visualizations\phase_1_r2_distribution.png)

![Visualization](data\ml_market_intelligence\custom_reports\deep_analysis\visualizations\phase_1_correlation_heatmap.png)



### Dataset Performance Ranking

| Rank | Dataset | MAPE | R² |
| --- | --- | --- | --- |
| 1 | zenodo_broadband_brazil | 0.00% | 1.000 |
| 2 | brazilian_demand_factors | 10.55% | -1.158 |
| 3 | unified_dataset_with_factors | 17.88% | -5.431 |
| 4 | brazilian_operators_structured | 18.05% | -0.026 |
| 5 | kaggle_daily_demand | 18.31% | -0.013 |
| 6 | kaggle_equipment_failure | nan% | nan |
| 7 | github_network_fault | nan% | nan |
| 8 | kaggle_smart_logistics | nan% | nan |


### Business Insights

#### Top Performers (MAPE < 15%)
- **zenodo_broadband_brazil**: MAPE = 0.00%, R² = 1.000
- **brazilian_demand_factors**: MAPE = 10.55%, R² = -1.158


#### Areas for Improvement (MAPE > 25%)
All datasets have MAPE < 25% - Excellent!

### Statistical Tests

#### Normality Tests
- **Shapiro-Wilk Test:** p-value = 0.048696383902310514
- **D'Agostino's Normality Test:** p-value = nan
- **Conclusion:** MAPE distribution is not normally distributed (α = 0.05)

#### Outlier Analysis
- **Outliers Detected:** 0 datasets
- **Outlier Percentage:** 0.0%
- **Recommendation:** No significant outliers detected

### Recommendations

1. **Model Optimization:** Focus on datasets with MAPE > 25% for hyperparameter tuning
2. **Feature Engineering:** Expand feature set for underperforming datasets
3. **Ensemble Methods:** Consider ensemble models for improved accuracy
4. **Data Quality:** Review outliers for potential data quality issues
                

