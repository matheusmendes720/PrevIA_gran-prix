# 💻 REQUISITOS DE CÓDIGO DETALHADOS
## Nova Corrente - ML Market Intelligence System

**Versão:** 1.0  
**Data:** Novembro 2025  
**Status:** Especificações de Código Completas

---

## 📋 ÍNDICE

1. [Padrões de Código](#padroes)
2. [Estrutura de Arquivos](#estrutura)
3. [Interfaces e Contratos](#interfaces)
4. [Tratamento de Erros](#erros)
5. [Logging e Monitoramento](#logging)
6. [Testes](#testes)
7. [Documentação](#documentacao)
8. [Performance](#performance)

---

<a name="padroes"></a>
## 📐 PADRÕES DE CÓDIGO

### 1.1 Python Style Guide

#### PEP 8 Compliance
- **Line Length:** Máximo 100 caracteres (exceções com justificativa)
- **Indentation:** 4 espaços (não tabs)
- **Imports:** Organizados (stdlib, third-party, local)
- **Naming:**
  - Classes: `PascalCase`
  - Funções/Métodos: `snake_case`
  - Constantes: `UPPER_SNAKE_CASE`
  - Privados: `_leading_underscore`

#### Exemplo de Código Padrão:
```python
"""
Module: market_intelligence_service.py

Service for market intelligence analysis and reporting.
"""
from typing import Dict, List, Optional, Tuple, Any
from datetime import date, datetime
import pandas as pd
import numpy as np

from backend.config.logging_config import get_logger
from backend.services.database_service import db_service
from backend.exceptions import MarketIntelligenceError

logger = get_logger('nova_corrente.services.market_intelligence')


class MarketIntelligenceService:
    """
    Service for comprehensive market intelligence analysis.
    
    This service provides analysis of market size, competitive landscape,
    regulatory impact, and strategic recommendations.
    
    Attributes:
        config: Service configuration dictionary
        cache: Cache manager for storing analysis results
    """
    
    # Class constants
    DEFAULT_FORECAST_HORIZON: int = 12
    MAX_DATASETS: int = 48
    CACHE_TTL: int = 3600  # 1 hour
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Market Intelligence Service.
        
        Args:
            config: Optional configuration dictionary with service parameters
            
        Raises:
            ValueError: If configuration is invalid
        """
        self.config = config or {}
        self._validate_config()
        logger.info("MarketIntelligenceService initialized")
    
    def analyze_market_size(
        self,
        datasets: Dict[str, pd.DataFrame],
        forecast_horizon: int = DEFAULT_FORECAST_HORIZON
    ) -> Dict[str, Any]:
        """
        Analyze market size and growth projections.
        
        This method processes multiple datasets to calculate Total Addressable
        Market (TAM), Serviceable Addressable Market (SAM), and growth rates.
        
        Args:
            datasets: Dictionary mapping dataset names to DataFrames
            forecast_horizon: Number of months to forecast (default: 12)
            
        Returns:
            Dictionary containing:
                - tam: Total Addressable Market
                - sam: Serviceable Addressable Market
                - growth_rate: CAGR percentage
                - forecast: Monthly forecast data
                
        Raises:
            MarketIntelligenceError: If analysis fails
            ValueError: If datasets is empty or invalid
            
        Example:
            >>> service = MarketIntelligenceService()
            >>> datasets = {'anatel': df1, 'operators': df2}
            >>> result = service.analyze_market_size(datasets, forecast_horizon=12)
            >>> print(result['tam'])
            1000000000.0
        """
        if not datasets:
            raise ValueError("Datasets dictionary cannot be empty")
        
        if len(datasets) > self.MAX_DATASETS:
            raise ValueError(
                f"Maximum {self.MAX_DATASETS} datasets allowed, "
                f"got {len(datasets)}"
            )
        
        try:
            logger.info(
                f"Starting market size analysis for {len(datasets)} datasets, "
                f"forecast horizon: {forecast_horizon} months"
            )
            
            # Implementation here
            result = self._calculate_market_size(datasets, forecast_horizon)
            
            logger.info("Market size analysis completed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Market size analysis failed: {e}")
            raise MarketIntelligenceError(f"Analysis failed: {e}") from e
    
    def _validate_config(self) -> None:
        """
        Validate service configuration.
        
        Raises:
            ValueError: If configuration is invalid
        """
        # Validation logic here
        pass
    
    def _calculate_market_size(
        self,
        datasets: Dict[str, pd.DataFrame],
        forecast_horizon: int
    ) -> Dict[str, Any]:
        """
        Internal method to calculate market size.
        
        Args:
            datasets: Dictionary of datasets
            forecast_horizon: Forecast horizon in months
            
        Returns:
            Market size analysis results
        """
        # Implementation here
        return {}
```

### 1.2 Type Hints

#### Requisitos
- **Todas as funções públicas:** Type hints obrigatórios
- **Retornos:** Sempre especificar tipo de retorno
- **Optional/Union:** Usar quando apropriado
- **Generics:** Usar para containers (List, Dict, etc.)

#### Exemplos:
```python
from typing import Dict, List, Optional, Union, Tuple

# Simple types
def calculate_total(items: List[float]) -> float:
    return sum(items)

# Optional parameters
def process_data(
    data: pd.DataFrame,
    threshold: Optional[float] = None
) -> Dict[str, Any]:
    pass

# Union types
def parse_value(value: Union[str, int, float]) -> float:
    if isinstance(value, str):
        return float(value)
    return float(value)

# Complex types
def analyze_market(
    datasets: Dict[str, pd.DataFrame],
    config: Optional[Dict[str, Any]] = None
) -> Tuple[float, float, List[float]]:
    return (tam, sam, forecast)
```

### 1.3 Docstrings

#### Google Style Docstrings
```python
def complex_function(
    param1: str,
    param2: int,
    param3: Optional[float] = None
) -> Dict[str, Any]:
    """
    Brief description of what the function does.
    
    Longer description explaining the function in more detail, including
    any important context, algorithms used, or edge cases handled.
    
    Args:
        param1: Description of param1. Should be a valid string.
        param2: Description of param2. Must be positive integer.
        param3: Optional description of param3. Defaults to None.
        
    Returns:
        Dictionary containing:
            - key1: Description of key1
            - key2: Description of key2
            
    Raises:
        ValueError: If param1 is empty or param2 is negative
        TypeError: If param1 is not a string
        
    Example:
        >>> result = complex_function("test", 10, 3.14)
        >>> print(result['key1'])
        'value1'
        
    Note:
        Additional notes about the function, implementation details,
        or usage warnings.
    """
    pass
```

---

<a name="estrutura"></a>
## 📁 ESTRUTURA DE ARQUIVOS

### 2.1 Organização de Módulos

```
backend/
├── algorithms/                    # Algoritmos de negócio
│   ├── __init__.py               # Exports públicos
│   ├── reorder_point_calculator.py
│   ├── safety_stock_calculator.py
│   ├── demand_forecaster.py
│   ├── abc_classifier.py
│   ├── anomaly_detector.py
│   └── sla_calculator.py
│
├── services/                      # Serviços de aplicação
│   ├── __init__.py
│   ├── database_service.py
│   ├── material_service.py
│   ├── feature_service.py
│   ├── prediction_service.py
│   ├── analytics_service.py
│   ├── market_intelligence_service.py
│   │
│   ├── ml_models/                # Modelos ML
│   │   ├── __init__.py
│   │   ├── base.py               # BaseModel interface
│   │   ├── prophet_model.py
│   │   ├── arima_model.py
│   │   ├── lstm_model.py
│   │   ├── ensemble_model.py
│   │   └── model_registry.py
│   │
│   └── feature_engineering/      # Feature engineering
│       ├── __init__.py
│       ├── feature_pipeline.py
│       ├── temporal_features.py
│       ├── statistical_features.py
│       ├── external_features.py
│       ├── hierarchical_features.py
│       └── expanded_features.py
│
├── data_structures/              # Estruturas de dados
│   ├── __init__.py
│   ├── time_series.py
│   ├── feature_vector.py
│   ├── prediction_result.py
│   ├── material_context.py
│   └── prediction_batch.py
│
├── config/                       # Configurações
│   ├── __init__.py
│   ├── database_config.py
│   ├── ml_config.py
│   ├── feature_config.py
│   ├── logging_config.py
│   └── api_config.py
│
├── exceptions/                   # Exceções customizadas
│   ├── __init__.py
│   ├── base.py
│   ├── data_errors.py
│   ├── model_errors.py
│   └── service_errors.py
│
└── tests/                        # Testes
    ├── unit/
    ├── integration/
    └── performance/
```

### 2.2 __init__.py Exports

#### Padrão de Exports
```python
"""
Market Intelligence Service Module.

This module provides market intelligence analysis capabilities.
"""
from backend.services.market_intelligence_service import (
    MarketIntelligenceService,
    MarketSizeAnalysis,
    CompetitiveAnalysis,
    RegulatoryImpactAnalysis
)

__all__ = [
    'MarketIntelligenceService',
    'MarketSizeAnalysis',
    'CompetitiveAnalysis',
    'RegulatoryImpactAnalysis',
]
```

---

<a name="interfaces"></a>
## 🔌 INTERFACES E CONTRATOS

### 3.1 Interface Base para Modelos ML

```python
"""
Base model interface for all ML models.
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
import pandas as pd
import numpy as np

from backend.data_structures.prediction_result import PredictionResult


class BaseModel(ABC):
    """
    Base interface for all forecasting models.
    
    All ML models must implement this interface to ensure consistency
    and interoperability.
    """
    
    def __init__(self, **kwargs):
        """
        Initialize base model.
        
        Args:
            **kwargs: Model-specific configuration parameters
        """
        self.fitted = False
        self.model = None
        self.config = kwargs
    
    @abstractmethod
    def train(
        self,
        data: pd.DataFrame,
        target_column: str,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Train the model on provided data.
        
        Args:
            data: Training data as DataFrame
            target_column: Name of target column
            **kwargs: Additional model-specific parameters
            
        Returns:
            Dictionary with training results:
                - metrics: Performance metrics (MAPE, MAE, RMSE, R²)
                - model_info: Model information
                - training_time: Time taken to train
                
        Raises:
            ValueError: If data is invalid
            ModelTrainingError: If training fails
        """
        pass
    
    @abstractmethod
    def predict(
        self,
        steps: int,
        future_data: Optional[pd.DataFrame] = None,
        **kwargs
    ) -> PredictionResult:
        """
        Generate predictions.
        
        Args:
            steps: Number of steps to forecast
            future_data: Optional future data for external regressors
            **kwargs: Additional prediction parameters
            
        Returns:
            PredictionResult with:
                - predictions: Array of predicted values
                - confidence_intervals: Optional confidence intervals
                - metadata: Prediction metadata
                
        Raises:
            ModelNotFittedError: If model not trained
            PredictionError: If prediction fails
        """
        pass
    
    @abstractmethod
    def save(self, path: str) -> None:
        """
        Save model to disk.
        
        Args:
            path: Path to save model
            
        Raises:
            IOError: If save fails
        """
        pass
    
    @abstractmethod
    def load(self, path: str) -> None:
        """
        Load model from disk.
        
        Args:
            path: Path to load model from
            
        Raises:
            FileNotFoundError: If model file not found
            IOError: If load fails
        """
        pass
    
    def get_params(self) -> Dict[str, Any]:
        """
        Get model parameters.
        
        Returns:
            Dictionary of model parameters
        """
        return self.config.copy()
    
    def set_params(self, **params) -> None:
        """
        Set model parameters.
        
        Args:
            **params: Parameters to set
        """
        self.config.update(params)
    
    def get_feature_importance(self) -> Optional[Dict[str, float]]:
        """
        Get feature importance if available.
        
        Returns:
            Dictionary mapping feature names to importance scores,
            or None if not available
        """
        return None
    
    def validate(
        self,
        data: pd.DataFrame,
        target_column: str
    ) -> Dict[str, float]:
        """
        Validate model on test data.
        
        Args:
            data: Test data
            target_column: Name of target column
            
        Returns:
            Dictionary with validation metrics
        """
        if not self.fitted:
            raise ModelNotFittedError("Model must be trained before validation")
        
        predictions = self.predict(len(data))
        actual = data[target_column].values
        
        return {
            'mape': self._calculate_mape(actual, predictions.predictions),
            'mae': self._calculate_mae(actual, predictions.predictions),
            'rmse': self._calculate_rmse(actual, predictions.predictions),
            'r2': self._calculate_r2(actual, predictions.predictions)
        }
```

### 3.2 Contrato de Feature Extractor

```python
"""
Base interface for feature extractors.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any
from datetime import date

from backend.data_structures.feature_vector import FeatureVector


class BaseFeatureExtractor(ABC):
    """
    Base interface for all feature extractors.
    """
    
    @abstractmethod
    def extract(
        self,
        material_id: int,
        date_ref: date
    ) -> Dict[str, Any]:
        """
        Extract features.
        
        Args:
            material_id: Material ID
            date_ref: Reference date
            
        Returns:
            Dictionary mapping feature names to values
        """
        pass
    
    @abstractmethod
    def get_feature_names(self) -> List[str]:
        """
        Get list of feature names this extractor produces.
        
        Returns:
            List of feature names
        """
        pass
    
    def validate_features(
        self,
        features: Dict[str, Any]
    ) -> bool:
        """
        Validate extracted features.
        
        Args:
            features: Dictionary of features
            
        Returns:
            True if valid, False otherwise
        """
        required_features = set(self.get_feature_names())
        extracted_features = set(features.keys())
        
        return required_features.issubset(extracted_features)
```

---

<a name="erros"></a>
## ⚠️ TRATAMENTO DE ERROS

### 4.1 Hierarquia de Exceções

```python
"""
Custom exceptions for Nova Corrente system.
"""


class NovaCorrenteError(Exception):
    """Base exception for all Nova Corrente errors."""
    pass


class DataError(NovaCorrenteError):
    """Base exception for data-related errors."""
    pass


class DataValidationError(DataError):
    """Raised when data validation fails."""
    pass


class DataNotFoundError(DataError):
    """Raised when requested data is not found."""
    pass


class ModelError(NovaCorrenteError):
    """Base exception for model-related errors."""
    pass


class ModelNotFittedError(ModelError):
    """Raised when model is used before training."""
    pass


class ModelTrainingError(ModelError):
    """Raised when model training fails."""
    pass


class PredictionError(ModelError):
    """Raised when prediction fails."""
    pass


class ServiceError(NovaCorrenteError):
    """Base exception for service-related errors."""
    pass


class MarketIntelligenceError(ServiceError):
    """Raised when market intelligence analysis fails."""
    pass
```

### 4.2 Padrão de Tratamento de Erros

```python
from backend.exceptions import (
    DataValidationError,
    ModelTrainingError,
    PredictionError
)
from backend.config.logging_config import get_logger

logger = get_logger(__name__)


def process_with_error_handling(data: pd.DataFrame) -> Dict[str, Any]:
    """
    Example of proper error handling.
    """
    try:
        # Validate input
        if data.empty:
            raise DataValidationError("Data cannot be empty")
        
        if 'required_column' not in data.columns:
            raise DataValidationError(
                f"Required column 'required_column' not found. "
                f"Available columns: {list(data.columns)}"
            )
        
        # Process data
        result = perform_processing(data)
        
        logger.info(f"Successfully processed {len(data)} records")
        return result
        
    except DataValidationError as e:
        # Log and re-raise validation errors
        logger.error(f"Data validation failed: {e}")
        raise
        
    except Exception as e:
        # Wrap unexpected errors
        logger.exception(f"Unexpected error during processing: {e}")
        raise ModelTrainingError(
            f"Failed to process data: {e}"
        ) from e
```

---

<a name="logging"></a>
## 📝 LOGGING E MONITORAMENTO

### 5.1 Configuração de Logging

```python
"""
Logging configuration for Nova Corrente.
"""
import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler


def get_logger(name: str) -> logging.Logger:
    """
    Get logger instance for module.
    
    Args:
        name: Logger name (typically __name__)
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_format)
        
        # File handler
        log_dir = Path('logs')
        log_dir.mkdir(exist_ok=True)
        file_handler = RotatingFileHandler(
            log_dir / 'nova_corrente.log',
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(logging.DEBUG)
        file_format = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - '
            '%(filename)s:%(lineno)d - %(message)s'
        )
        file_handler.setFormatter(file_format)
        
        # Configure logger
        logger.setLevel(logging.DEBUG)
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
    
    return logger
```

### 5.2 Uso de Logging

```python
from backend.config.logging_config import get_logger

logger = get_logger('nova_corrente.services.example')


class ExampleService:
    """Example service with proper logging."""
    
    def process_data(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Process data with comprehensive logging.
        """
        logger.info(f"Starting data processing for {len(data)} records")
        logger.debug(f"Data columns: {list(data.columns)}")
        
        try:
            # Processing steps
            step1_result = self._step1(data)
            logger.debug(f"Step 1 completed: {len(step1_result)} items")
            
            step2_result = self._step2(step1_result)
            logger.debug(f"Step 2 completed: {len(step2_result)} items")
            
            logger.info("Data processing completed successfully")
            return step2_result
            
        except ValueError as e:
            logger.warning(f"Data validation issue: {e}")
            # Handle and continue or raise
            
        except Exception as e:
            logger.error(f"Unexpected error: {e}", exc_info=True)
            raise
```

---

<a name="testes"></a>
## 🧪 TESTES

### 6.1 Estrutura de Testes

```
tests/
├── unit/                          # Testes unitários
│   ├── algorithms/
│   │   ├── test_reorder_point_calculator.py
│   │   └── test_safety_stock_calculator.py
│   ├── services/
│   │   ├── ml_models/
│   │   └── feature_engineering/
│   └── data_structures/
│
├── integration/                   # Testes de integração
│   ├── test_forecast_pipeline.py
│   ├── test_feature_pipeline.py
│   └── test_market_intelligence.py
│
└── performance/                   # Testes de performance
    ├── test_feature_extraction_performance.py
    ├── test_model_training_performance.py
    └── test_api_performance.py
```

### 6.2 Exemplo de Teste Unitário

```python
"""
Unit tests for ReorderPointCalculator.
"""
import pytest
import numpy as np
from backend.algorithms.reorder_point_calculator import ReorderPointCalculator
from backend.exceptions import ValueError


class TestReorderPointCalculator:
    """Test suite for ReorderPointCalculator."""
    
    @pytest.fixture
    def calculator(self):
        """Create calculator instance."""
        return ReorderPointCalculator()
    
    def test_calculate_basic(self, calculator):
        """Test basic PP calculation."""
        result = calculator.calculate(
            demand=10.0,
            lead_time_days=14.0,
            safety_stock=20.0
        )
        assert result == 160.0
        assert isinstance(result, float)
    
    def test_calculate_with_zero_safety_stock(self, calculator):
        """Test PP calculation with zero safety stock."""
        result = calculator.calculate(
            demand=10.0,
            lead_time_days=14.0,
            safety_stock=0.0
        )
        assert result == 140.0
    
    def test_calculate_with_uncertainty(self, calculator):
        """Test PP calculation with uncertainty."""
        result = calculator.calculate_with_uncertainty(
            demand_mean=10.0,
            demand_std=2.5,
            lead_time_mean=14.0,
            lead_time_std=3.0,
            service_level=0.95
        )
        
        assert 'reorder_point' in result
        assert 'safety_stock' in result
        assert 'expected_demand_lt' in result
        assert 'z_score' in result
        
        assert result['reorder_point'] > 0
        assert result['safety_stock'] > 0
        assert result['expected_demand_lt'] == 140.0
        assert abs(result['z_score'] - 1.65) < 0.01
    
    def test_validate_negative_demand(self, calculator):
        """Test validation of negative demand."""
        with pytest.raises(ValueError):
            calculator.calculate(demand=-1.0, lead_time_days=14.0)
    
    def test_validate_zero_lead_time(self, calculator):
        """Test validation of zero lead time."""
        with pytest.raises(ValueError):
            calculator.calculate(demand=10.0, lead_time_days=0.0)
    
    @pytest.mark.parametrize("demand,lt,ss,expected", [
        (10.0, 14.0, 20.0, 160.0),
        (5.0, 7.0, 10.0, 45.0),
        (20.0, 30.0, 50.0, 650.0),
    ])
    def test_calculate_multiple_scenarios(
        self,
        calculator,
        demand,
        lt,
        ss,
        expected
    ):
        """Test PP calculation with multiple scenarios."""
        result = calculator.calculate(demand, lt, ss)
        assert abs(result - expected) < 0.01
```

### 6.3 Exemplo de Teste de Integração

```python
"""
Integration tests for forecast pipeline.
"""
import pytest
import pandas as pd
from datetime import date, timedelta

from backend.services.ml_models.prophet_model import ProphetModel
from backend.services.feature_engineering.feature_pipeline import FeaturePipeline
from backend.algorithms.demand_forecaster import DemandForecaster


class TestForecastPipeline:
    """Integration tests for complete forecast pipeline."""
    
    @pytest.fixture
    def sample_data(self):
        """Create sample time series data."""
        dates = pd.date_range(
            start='2023-01-01',
            end='2024-12-31',
            freq='D'
        )
        values = np.random.normal(10, 2, len(dates))
        return pd.DataFrame({
            'ds': dates,
            'y': values
        })
    
    def test_end_to_end_forecast(self, sample_data):
        """Test complete forecast pipeline."""
        # 1. Train model
        model = ProphetModel()
        training_result = model.train(
            sample_data,
            date_column='ds',
            value_column='y'
        )
        
        assert training_result['metrics']['mape'] < 0.20
        assert model.fitted is True
        
        # 2. Generate forecast
        forecast = model.predict(steps=30)
        
        assert len(forecast.predictions) == 30
        assert forecast.confidence_intervals is not None
        
        # 3. Validate forecast
        assert all(p > 0 for p in forecast.predictions)
```

---

<a name="documentacao"></a>
## 📚 DOCUMENTAÇÃO

### 7.1 Documentação de Módulos

Cada módulo deve ter:
- **Module docstring:** Descrição do módulo
- **Class docstrings:** Descrição de cada classe
- **Method docstrings:** Descrição de cada método público
- **Type hints:** Em todas as assinaturas
- **Examples:** Exemplos de uso quando apropriado

### 7.2 README por Módulo

Cada módulo principal deve ter README.md com:
- Descrição do módulo
- Exemplos de uso
- API reference
- Dependências
- Testes

---

<a name="performance"></a>
## ⚡ PERFORMANCE

### 8.1 Otimizações Requeridas

#### Caching
- Features calculadas: Cache com TTL de 1 hora
- Modelos treinados: Cache em memória
- Resultados de queries: Cache com TTL de 15 minutos

#### Paralelização
- Feature extraction: Processamento paralelo quando possível
- Model training: Suporte a múltiplos cores
- Batch processing: Processamento em lote

#### Otimizações de Código
- Evitar loops desnecessários
- Usar vectorização (NumPy/Pandas)
- Lazy evaluation quando apropriado
- Profiling e otimização de hotspots

---

## ✅ CHECKLIST DE CÓDIGO

### Antes de Commitar
- [ ] Código segue PEP 8
- [ ] Type hints em todas as funções
- [ ] Docstrings completas
- [ ] Testes unitários passando
- [ ] Cobertura de testes ≥ 80%
- [ ] Linting sem erros (pylint ≥ 8.0)
- [ ] Sem imports não utilizados
- [ ] Tratamento de erros adequado
- [ ] Logging implementado
- [ ] Performance validada

---

**Nova Corrente Grand Prix SENAI - Code Requirements v1.0**

