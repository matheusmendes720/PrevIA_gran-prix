# 🚀 GUIA DE IMPLEMENTAÇÃO: USANDO CLASSES EXISTENTES
## Nova Corrente - ML Market Intelligence Pipeline

**IMPORTANTE:** Este guia mostra como implementar os pipelines usando as **classes já existentes** no projeto, não criando novas classes.

---

## 📋 MAPEAMENTO COMPLETO: PLANO → CLASSES EXISTENTES

### 1. Data Preparation & Integration

#### ✅ Usar Classes Existentes:
```python
# backend/services/database_service.py
from backend.services.database_service import db_service

# Para acesso a dados
query = "SELECT * FROM ..."
data = db_service.execute_query(query)
df = pd.DataFrame(data)
```

#### ✅ Usar Estruturas de Dados Existentes:
```python
# backend/data_structures/time_series.py
from backend.data_structures.time_series import TimeSeries

# Criar TimeSeries a partir de dados
ts = TimeSeries.from_dataframe(df, date_column='date', value_column='quantity')
```

---

### 2. Feature Engineering

#### ✅ Usar FeaturePipeline Existente:
```python
# backend/services/feature_engineering/feature_pipeline.py
from backend.services.feature_engineering.feature_pipeline import FeaturePipeline

feature_pipeline = FeaturePipeline()

# Extrair todas as features para um material
feature_vector = feature_pipeline.extract_all_features(
    material_id=123,
    date_ref=date.today(),
    include_temporal=True,
    include_statistical=True,
    include_external=True,
    include_hierarchical=True,
    include_expanded=True
)
```

#### ✅ Usar Extractors Individuais:
```python
# Features temporais
from backend.services.feature_engineering.temporal_features import temporal_feature_extractor
temporal_features = temporal_feature_extractor.extract_all_temporal_features(date.today())

# Features estatísticas
from backend.services.feature_engineering.statistical_features import statistical_feature_extractor
statistical_features = statistical_feature_extractor.extract_all_statistical_features(series)

# Features externas (clima, economia, 5G)
from backend.services.feature_engineering.external_features import external_feature_extractor
external_features = external_feature_extractor.extract_all_external_features(date.today())

# Features hierárquicas
from backend.services.feature_engineering.hierarchical_features import hierarchical_feature_extractor
hierarchical_features = hierarchical_feature_extractor.extract_all_hierarchical_features(material_id)

# Features expandidas
from backend.services.feature_engineering.expanded_features import expanded_feature_extractor
expanded_features = expanded_feature_extractor.extract_all_expanded_features(date.today())
```

---

### 3. ML Models

#### ✅ Usar Modelos ML Existentes:
```python
# Prophet Model
from backend.services.ml_models.prophet_model import ProphetModel
prophet = ProphetModel()
result = prophet.train(data, date_column='ds', value_column='y', external_regressors=['temp', 'precip'])
forecast = prophet.predict(steps=30)

# ARIMA Model
from backend.services.ml_models.arima_model import ARIMAModel
arima = ARIMAModel()
result = arima.train(data, target_column='y', external_regressors=['temp', 'precip'])
forecast = arima.predict(steps=30)

# LSTM Model
from backend.services.ml_models.lstm_model import LSTMModel
lstm = LSTMModel()
result = lstm.train(data, target_column='y', sequence_length=60)
forecast = lstm.predict(steps=30)

# Ensemble Model
from backend.services.ml_models.ensemble_model import EnsembleModel
ensemble = EnsembleModel()
ensemble.add_model('prophet', prophet)
ensemble.add_model('arima', arima)
ensemble.add_model('lstm', lstm)
forecast = ensemble.predict(steps=30)
```

#### ✅ Usar Model Registry:
```python
# backend/services/ml_models/model_registry.py
from backend.services.ml_models.model_registry import model_registry

# Salvar modelo
model_registry.save_model('demand_forecast_v1', prophet)

# Carregar modelo
model = model_registry.load_model('demand_forecast_v1')
```

---

### 4. Core Algorithms

#### ✅ Usar Algoritmos Existentes:
```python
# Reorder Point Calculator
from backend.algorithms.reorder_point_calculator import ReorderPointCalculator
pp_calc = ReorderPointCalculator()
pp = pp_calc.calculate(demand=10.0, lead_time_days=14.0, safety_stock=20.0)

# Com incerteza
result = pp_calc.calculate_with_uncertainty(
    demand_mean=10.0,
    demand_std=2.5,
    lead_time_mean=14.0,
    lead_time_std=3.0,
    service_level=0.95
)

# Safety Stock Calculator
from backend.algorithms.safety_stock_calculator import SafetyStockCalculator
ss_calc = SafetyStockCalculator()
ss = ss_calc.calculate(
    demand_mean=10.0,
    demand_std=2.5,
    lead_time_mean=14.0,
    service_level=0.95
)

# Demand Forecaster
from backend.algorithms.demand_forecaster import DemandForecaster
forecaster = DemandForecaster()
forecast = forecaster.forecast(
    time_series=ts,
    horizon_days=30,
    method='ensemble'
)

# ABC Classifier
from backend.algorithms.abc_classifier import ABCClassifier
abc = ABCClassifier()
classification = abc.classify(items_demand_dict)

# Anomaly Detector
from backend.algorithms.anomaly_detector import AnomalyDetector
detector = AnomalyDetector()
anomalies = detector.detect(time_series=ts, method='isolation_forest')

# SLA Calculator
from backend.algorithms.sla_calculator import SLACalculator
sla_calc = SLACalculator()
penalty = sla_calc.calculate_penalty(
    service_level=0.92,
    target_service_level=0.95,
    contract_value=100000.0
)
```

---

### 5. Processamento de Datasets

#### ✅ Função para Processar Dataset usando Classes Existentes:
```python
# scripts/dataset_processing/process_dataset.py
def process_dataset(dataset_name, raw_data):
    """
    Processa dataset usando classes existentes
    NÃO criar novas classes!
    """
    from backend.services.feature_engineering.feature_pipeline import FeaturePipeline
    from backend.algorithms.demand_forecaster import DemandForecaster
    from backend.algorithms.reorder_point_calculator import ReorderPointCalculator
    from backend.algorithms.safety_stock_calculator import SafetyStockCalculator
    from backend.algorithms.abc_classifier import ABCClassifier
    from backend.services.ml_models.prophet_model import ProphetModel
    from backend.services.ml_models.ensemble_model import EnsembleModel
    from backend.data_structures.time_series import TimeSeries
    
    # 1. Preparar dados
    df = pd.DataFrame(raw_data)
    
    # 2. Criar TimeSeries
    ts = TimeSeries.from_dataframe(df, date_column='date', value_column='quantity')
    
    # 3. Extrair features
    feature_pipeline = FeaturePipeline()
    # ... extrair features conforme necessário
    
    # 4. Treinar modelos
    prophet = ProphetModel()
    prophet.train(df, date_column='date', value_column='quantity')
    
    # 5. Fazer forecast
    forecaster = DemandForecaster()
    forecast = forecaster.forecast(ts, horizon_days=30)
    
    # 6. Calcular PP e SS
    pp_calc = ReorderPointCalculator()
    ss_calc = SafetyStockCalculator()
    
    # 7. Classificação ABC
    abc = ABCClassifier()
    classification = abc.classify(items_demand_dict)
    
    return {
        'forecast': forecast,
        'reorder_points': pp_results,
        'safety_stocks': ss_results,
        'abc_classification': classification
    }
```

---

### 6. Pipeline Completo de Market Intelligence

#### ✅ Script que Usa Todas as Classes Existentes:
```python
# scripts/ml_processing/market_intelligence_pipeline.py
"""
Pipeline completo de Market Intelligence usando classes existentes
"""
from backend.services.database_service import db_service
from backend.services.feature_engineering.feature_pipeline import FeaturePipeline
from backend.services.ml_models.prophet_model import ProphetModel
from backend.services.ml_models.arima_model import ARIMAModel
from backend.services.ml_models.ensemble_model import EnsembleModel
from backend.algorithms.demand_forecaster import DemandForecaster
from backend.algorithms.reorder_point_calculator import ReorderPointCalculator
from backend.algorithms.safety_stock_calculator import SafetyStockCalculator
from backend.algorithms.abc_classifier import ABCClassifier
from backend.data_structures.time_series import TimeSeries
from backend.data_structures.feature_vector import FeatureVector
import pandas as pd

def run_market_intelligence_pipeline(material_id, date_ref=None):
    """
    Executa pipeline completo usando classes existentes
    """
    if date_ref is None:
        date_ref = date.today()
    
    # 1. Obter dados históricos
    query = f"""
        SELECT data_referencia, quantidade_final
        FROM MaterialHistorico
        WHERE material_id = {material_id}
        ORDER BY data_referencia
    """
    data = db_service.execute_query(query)
    df = pd.DataFrame(data)
    
    # 2. Criar TimeSeries
    ts = TimeSeries.from_dataframe(df, date_column='data_referencia', value_column='quantidade_final')
    
    # 3. Extrair features
    feature_pipeline = FeaturePipeline()
    feature_vector = feature_pipeline.extract_all_features(
        material_id=material_id,
        date_ref=date_ref
    )
    
    # 4. Treinar modelos
    prophet = ProphetModel()
    prophet_result = prophet.train(
        df,
        date_column='data_referencia',
        value_column='quantidade_final',
        external_regressors=feature_vector.get_external_regressor_names()
    )
    
    arima = ARIMAModel()
    arima_result = arima.train(
        df,
        target_column='quantidade_final',
        external_regressors=feature_vector.get_external_regressor_names()
    )
    
    # 5. Ensemble
    ensemble = EnsembleModel()
    ensemble.add_model('prophet', prophet)
    ensemble.add_model('arima', arima)
    ensemble_forecast = ensemble.predict(steps=30)
    
    # 6. Demand Forecaster
    forecaster = DemandForecaster()
    forecast = forecaster.forecast(ts, horizon_days=30, method='ensemble')
    
    # 7. Calcular PP e SS
    demand_mean = df['quantidade_final'].mean()
    demand_std = df['quantidade_final'].std()
    
    ss_calc = SafetyStockCalculator()
    ss = ss_calc.calculate(
        demand_mean=demand_mean,
        demand_std=demand_std,
        lead_time_mean=14.0,
        service_level=0.95
    )
    
    pp_calc = ReorderPointCalculator()
    pp = pp_calc.calculate(
        demand=demand_mean,
        lead_time_days=14.0,
        safety_stock=ss
    )
    
    # 8. ABC Classification
    items_demand = {material_id: demand_mean}
    abc = ABCClassifier()
    classification = abc.classify(items_demand)
    
    return {
        'material_id': material_id,
        'forecast': forecast,
        'reorder_point': pp,
        'safety_stock': ss,
        'abc_classification': classification,
        'model_performance': {
            'prophet': prophet_result,
            'arima': arima_result
        }
    }
```

---

## 🎯 PRINCÍPIOS DE IMPLEMENTAÇÃO

### ✅ FAZER:
1. **Usar classes existentes** - Importar e usar as classes já implementadas
2. **Criar funções/scripts** - Criar funções que orquestram as classes existentes
3. **Compor funcionalidades** - Combinar múltiplas classes para criar pipelines
4. **Reutilizar código** - Aproveitar toda a lógica já implementada

### ❌ NÃO FAZER:
1. **Não criar novas classes** - Não duplicar funcionalidades já existentes
2. **Não reimplementar algoritmos** - Usar os algoritmos já implementados
3. **Não criar novos modelos base** - Usar ProphetModel, ARIMAModel, LSTMModel existentes
4. **Não duplicar feature engineering** - Usar FeaturePipeline e extractors existentes

---

## 📚 REFERÊNCIAS RÁPIDAS

### Localização das Classes:
- **Algoritmos:** `backend/algorithms/`
- **Modelos ML:** `backend/services/ml_models/`
- **Feature Engineering:** `backend/services/feature_engineering/`
- **Estruturas de Dados:** `backend/data_structures/`
- **Serviços:** `backend/services/`
- **Database:** `backend/services/database_service.py`

### Documentação:
- **README Services:** `backend/README_SERVICES.md`
- **Complete Implementation:** `docs/COMPLETE_IMPLEMENTATION_SUMMARY.md`
- **Benchmark Registry:** `docs/BENCHMARK_REGISTRY.md`

---

**Nova Corrente Grand Prix SENAI - ML Pipeline Implementation Guide**

