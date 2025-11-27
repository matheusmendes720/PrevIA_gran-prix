# Dataset Cluster Visualizations

**Generated:** 1764077253.0875769

This report provides comprehensive cluster visualizations for all datasets in the ML Market Intelligence pipeline.

---

## Performance Clusters

Datasets grouped by forecasting performance (MAPE):

```mermaid
graph TB
    subgraph "High Performers (MAPE < 10%)"
        HP_Zenodo_Broadband_Brazil["Zenodo Broadband Brazil"]
        HP_Brazilian_Fiber_Structured["Brazilian Fiber Structured"]
        HP_Brazilian_Iot_Structured["Brazilian Iot Structured"]
        HP_Brazilian_Operators_Structured["Brazilian Operators Structured"]
        HP_Kaggle_Cloud_Supply_Chain["Kaggle Cloud Supply Chain"]
    end
    subgraph "Medium Performers (MAPE 10-20%)"
        MP_Brazilian_Operators_Structured["Brazilian Operators Structured"]
        MP_Unified_Dataset_With_Factors["Unified Dataset With Factors"]
        MP_Kaggle_Daily_Demand["Kaggle Daily Demand"]
        MP_Brazilian_Demand_Factors["Brazilian Demand Factors"]
        MP_Brazilian_Iot_Structured["Brazilian Iot Structured"]
    end
    subgraph "Low Performers (MAPE > 20%)"
        LP_Brazilian_Fiber_Structured["Brazilian Fiber Structured"]
        LP_Kaggle_Cloud_Supply_Chain["Kaggle Cloud Supply Chain"]
        LP_Kaggle_Logistics_Warehouse["Kaggle Logistics Warehouse"]
        LP_Kaggle_Telecom_Network["Kaggle Telecom Network"]
        LP_Test_Dataset["Test Dataset"]
    end

    style HP_* fill:#c8e6c9
    style MP_* fill:#fff9c4
    style LP_* fill:#ffcdd2

```

### Cluster Statistics

- **High Performers (MAPE < 10%):** 5 datasets
- **Medium Performers (MAPE 10-20%):** 8 datasets
- **Low Performers (MAPE > 20%):** 6 datasets

---

## Market Segment Clusters

Datasets grouped by market segment:

```mermaid
graph TB
    subgraph "Telecom"
        Zenodo_Broadband_Brazil["Zenodo Broadband Brazil"]
        Brazilian_Operators_Structured["Brazilian Operators Structured"]
        Github_Network_Fault["Github Network Fault"]
        Kaggle_Telecom_Network["Kaggle Telecom Network"]
        Zenodo_Milan_Telecom["Zenodo Milan Telecom"]
        Brazilian_Operators_Structured["Brazilian Operators Structured"]
        Github_Network_Fault["Github Network Fault"]
        Kaggle_Telecom_Network["Kaggle Telecom Network"]
        Zenodo_Broadband_Brazil["Zenodo Broadband Brazil"]
        Zenodo_Milan_Telecom["Zenodo Milan Telecom"]
    end
    subgraph "Logistics"
        Kaggle_Smart_Logistics["Kaggle Smart Logistics"]
        Kaggle_Cloud_Supply_Chain["Kaggle Cloud Supply Chain"]
        Kaggle_Logistics_Warehouse["Kaggle Logistics Warehouse"]
        Kaggle_Supply_Chain["Kaggle Supply Chain"]
        Kaggle_Cloud_Supply_Chain["Kaggle Cloud Supply Chain"]
        Kaggle_Logistics_Warehouse["Kaggle Logistics Warehouse"]
        Kaggle_Smart_Logistics["Kaggle Smart Logistics"]
        Kaggle_Supply_Chain["Kaggle Supply Chain"]
    end
    subgraph "IoT"
        Brazilian_Iot_Structured["Brazilian Iot Structured"]
        Brazilian_Iot_Structured["Brazilian Iot Structured"]
    end
    subgraph "Supply Chain"
    end
    subgraph "Other"
        Kaggle_Equipment_Failure["Kaggle Equipment Failure"]
        Unified_Dataset_With_Factors["Unified Dataset With Factors"]
        Kaggle_Daily_Demand["Kaggle Daily Demand"]
        Brazilian_Demand_Factors["Brazilian Demand Factors"]
        Brazilian_Fiber_Structured["Brazilian Fiber Structured"]
        Kaggle_Retail_Inventory["Kaggle Retail Inventory"]
        Olist_Ecommerce["Olist Ecommerce"]
        Brazilian_Demand_Factors["Brazilian Demand Factors"]
        Brazilian_Fiber_Structured["Brazilian Fiber Structured"]
        Kaggle_Daily_Demand["Kaggle Daily Demand"]
        Kaggle_Equipment_Failure["Kaggle Equipment Failure"]
        Kaggle_Retail_Inventory["Kaggle Retail Inventory"]
        Olist_Ecommerce["Olist Ecommerce"]
        Test_Dataset["Test Dataset"]
    end

    Zenodo_Broadband_Brazil --> Kaggle_Smart_Logistics
    Kaggle_Smart_Logistics --> Brazilian_Iot_Structured

```

### Segment Distribution

- **Telecom:** 10 datasets
- **Logistics:** 8 datasets
- **IoT:** 2 datasets
- **Other:** 14 datasets

---

## Data Source Clusters

Datasets grouped by data source:

```mermaid
graph TB
    subgraph "ANATEL"
    end
    subgraph "Kaggle"
        Kaggle_Equipment_Failure["Kaggle Equipment Failure"]
        Kaggle_Daily_Demand["Kaggle Daily Demand"]
        Kaggle_Smart_Logistics["Kaggle Smart Logistics"]
        Kaggle_Cloud_Supply_Chain["Kaggle Cloud Supply Chain"]
        Kaggle_Logistics_Warehouse["Kaggle Logistics Warehouse"]
        Kaggle_Retail_Inventory["Kaggle Retail Inventory"]
        Kaggle_Supply_Chain["Kaggle Supply Chain"]
        Kaggle_Telecom_Network["Kaggle Telecom Network"]
        Kaggle_Cloud_Supply_Chain["Kaggle Cloud Supply Chain"]
        Kaggle_Daily_Demand["Kaggle Daily Demand"]
        Kaggle_Equipment_Failure["Kaggle Equipment Failure"]
        Kaggle_Logistics_Warehouse["Kaggle Logistics Warehouse"]
        Kaggle_Retail_Inventory["Kaggle Retail Inventory"]
        Kaggle_Smart_Logistics["Kaggle Smart Logistics"]
        Kaggle_Supply_Chain["Kaggle Supply Chain"]
        Kaggle_Telecom_Network["Kaggle Telecom Network"]
    end
    subgraph "Zenodo"
        Zenodo_Broadband_Brazil["Zenodo Broadband Brazil"]
        Zenodo_Milan_Telecom["Zenodo Milan Telecom"]
        Zenodo_Broadband_Brazil["Zenodo Broadband Brazil"]
        Zenodo_Milan_Telecom["Zenodo Milan Telecom"]
    end
    subgraph "GitHub"
        Github_Network_Fault["Github Network Fault"]
        Github_Network_Fault["Github Network Fault"]
    end
    subgraph "Brazilian Operators"
        Brazilian_Operators_Structured["Brazilian Operators Structured"]
        Brazilian_Demand_Factors["Brazilian Demand Factors"]
        Brazilian_Fiber_Structured["Brazilian Fiber Structured"]
        Brazilian_Iot_Structured["Brazilian Iot Structured"]
        Brazilian_Demand_Factors["Brazilian Demand Factors"]
        Brazilian_Fiber_Structured["Brazilian Fiber Structured"]
        Brazilian_Iot_Structured["Brazilian Iot Structured"]
        Brazilian_Operators_Structured["Brazilian Operators Structured"]
    end
    subgraph "Other"
        Unified_Dataset_With_Factors["Unified Dataset With Factors"]
        Olist_Ecommerce["Olist Ecommerce"]
        Olist_Ecommerce["Olist Ecommerce"]
        Test_Dataset["Test Dataset"]
    end

    Kaggle_Equipment_Failure --> Zenodo_Broadband_Brazil
    Zenodo_Broadband_Brazil --> Github_Network_Fault
    Github_Network_Fault --> Brazilian_Operators_Structured
    Brazilian_Operators_Structured --> Unified_Dataset_With_Factors

```

### Source Distribution

- **Kaggle:** 16 datasets
- **Zenodo:** 4 datasets
- **GitHub:** 2 datasets
- **Brazilian Operators:** 8 datasets
- **Other:** 4 datasets

---

## Cluster Insights

### Performance Insights

- High-performing datasets demonstrate excellent forecast accuracy
- Medium performers may benefit from feature engineering improvements
- Low performers require model tuning or alternative approaches

### Market Segment Insights

- Telecom datasets dominate the collection
- Logistics and supply chain data provide complementary insights
- IoT datasets offer emerging market intelligence

### Data Source Insights

- Multiple sources provide diverse perspectives
- Brazilian operator data offers local market intelligence
- Public datasets (Kaggle, Zenodo) provide validation benchmarks

---

## Recommendations

1. **Focus on High Performers:** Leverage successful patterns from high-performing datasets
2. **Improve Medium Performers:** Apply feature engineering techniques from high performers
3. **Investigate Low Performers:** Consider alternative models or data preprocessing
4. **Cross-Cluster Learning:** Apply insights from one cluster to similar datasets in others
