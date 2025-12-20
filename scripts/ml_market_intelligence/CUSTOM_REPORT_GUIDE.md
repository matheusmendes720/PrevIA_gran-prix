# Custom Technical Report Writing Guide

## 📝 Como Escrever Relatórios Técnicos Customizados

Este guia explica como criar relatórios técnicos customizados manualmente usando o sistema de templates.

---

## 🚀 Scripts Disponíveis

### 1. `generate_custom_technical_report.py`
Gera relatório técnico abrangente automaticamente com todas as análises.

**Uso:**
```bash
python scripts\ml_market_intelligence\generate_custom_technical_report.py
```

**Gera:**
- `comprehensive_technical_report.json`
- `comprehensive_technical_report.md`

### 2. `custom_report_template.py`
Permite criar relatórios customizados manualmente com templates pré-definidos.

**Uso:**
```bash
python scripts\ml_market_intelligence\custom_report_template.py
```

**Gera:**
- `arima_model_performance_analysis_YYYYMMDD.md`
- `inventory_optimization_analysis_report_YYYYMMDD.md`
- `dataset_quality_assessment_report_YYYYMMDD.md`

---

## ✍️ Escrevendo Relatórios Customizados Manualmente

### Exemplo 1: Relatório Customizado Simples

```python
from scripts.ml_market_intelligence.custom_report_template import CustomReportWriter

writer = CustomReportWriter()

sections = [
    {
        'title': 'Introdução',
        'content': 'Este é um relatório customizado sobre...'
    },
    {
        'title': 'Análise de Dados',
        'content': [
            'Ponto 1 da análise',
            'Ponto 2 da análise',
            'Ponto 3 da análise'
        ]
    },
    {
        'title': 'Resultados',
        'content': [
            {
                'type': 'table',
                'data': [
                    {'Métrica': 'MAPE', 'Valor': '12.5%'},
                    {'Métrica': 'MAE', 'Valor': '5.2'},
                    {'Métrica': 'RMSE', 'Valor': '6.8'}
                ]
            }
        ]
    }
]

report_path = writer.write_custom_report(
    title="Meu Relatório Customizado",
    sections=sections,
    author="Seu Nome",
    version="1.0"
)
```

### Exemplo 2: Relatório com Tabelas e Listas

```python
sections = [
    {
        'title': 'Performance por Dataset',
        'content': [
            {
                'type': 'table',
                'data': [
                    {'Dataset': 'Dataset A', 'MAPE': '10.5%', 'Status': 'Excelente'},
                    {'Dataset': 'Dataset B', 'MAPE': '15.2%', 'Status': 'Bom'},
                    {'Dataset': 'Dataset C', 'MAPE': '22.1%', 'Status': 'Aceitável'}
                ]
            }
        ]
    },
    {
        'title': 'Recomendações',
        'content': [
            {
                'type': 'list',
                'items': [
                    'Melhorar preprocessamento para Dataset C',
                    'Implementar ensemble model',
                    'Adicionar mais features temporais'
                ]
            }
        ]
    }
]
```

### Exemplo 3: Relatório com Código

```python
sections = [
    {
        'title': 'Exemplo de Código',
        'content': [
            {
                'type': 'code',
                'language': 'python',
                'code': '''
def calculate_mape(actual, forecast):
    return np.mean(np.abs((actual - forecast) / actual)) * 100
                '''
            }
        ]
    }
]
```

### Exemplo 4: Relatório com Subseções

```python
sections = [
    {
        'title': 'Análise Detalhada',
        'content': 'Conteúdo principal da seção...',
        'subsections': [
            {
                'title': 'Subseção 1',
                'content': 'Conteúdo da subseção 1...'
            },
            {
                'title': 'Subseção 2',
                'content': 'Conteúdo da subseção 2...'
            }
        ]
    }
]
```

---

## 📊 Templates Pré-Definidos

### 1. ARIMA Performance Report
Analisa performance do modelo ARIMA em todos os datasets.

**Características:**
- Tabela de métricas por dataset
- Categorização de performance
- Recomendações específicas

### 2. Inventory Optimization Report
Analisa cálculos de reorder point e safety stock.

**Características:**
- Tabela de reorder points
- Análise de safety stock
- Insights de otimização

### 3. Dataset Quality Report
Avalia qualidade dos datasets processados.

**Características:**
- Score de qualidade por dataset
- Distribuição de qualidade
- Recomendações de melhoria

---

## 🎨 Formatação Customizada

### Tabelas
```python
{
    'type': 'table',
    'data': [
        {'Coluna 1': 'Valor 1', 'Coluna 2': 'Valor 2'},
        {'Coluna 1': 'Valor 3', 'Coluna 2': 'Valor 4'}
    ]
}
```

### Listas
```python
{
    'type': 'list',
    'items': [
        'Item 1',
        'Item 2',
        'Item 3'
    ]
}
```

### Código
```python
{
    'type': 'code',
    'language': 'python',  # ou 'json', 'bash', etc.
    'code': 'print("Hello World")'
}
```

---

## 📁 Estrutura de Arquivos

```
data/ml_market_intelligence/custom_reports/
├── comprehensive_technical_report.json
├── comprehensive_technical_report.md
├── arima_model_performance_analysis_YYYYMMDD.md
├── inventory_optimization_analysis_report_YYYYMMDD.md
└── dataset_quality_assessment_report_YYYYMMDD.md
```

---

## 🔧 Criando Seu Próprio Relatório

1. **Importe o CustomReportWriter:**
```python
from scripts.ml_market_intelligence.custom_report_template import CustomReportWriter
```

2. **Defina as seções:**
```python
sections = [
    {
        'title': 'Título da Seção',
        'content': 'Conteúdo da seção...'
    }
]
```

3. **Gere o relatório:**
```python
writer = CustomReportWriter()
report_path = writer.write_custom_report(
    title="Título do Relatório",
    sections=sections,
    author="Seu Nome",
    version="1.0"
)
```

---

## 💡 Dicas

1. **Use tabelas para dados estruturados** - Mais fácil de ler
2. **Organize em seções lógicas** - Facilita navegação
3. **Inclua visualizações quando possível** - Gráficos ajudam
4. **Seja específico nas recomendações** - Ação acionável
5. **Mantenha consistência** - Use mesmo formato em todos os relatórios

---

## 📚 Exemplos de Uso

Veja os relatórios gerados em:
- `data/ml_market_intelligence/custom_reports/`

Todos os relatórios são salvos em formato Markdown para fácil leitura e edição manual.

---

## 🎯 Próximos Passos

1. Personalize os templates existentes
2. Crie novos templates para suas necessidades específicas
3. Integre com visualizações (gráficos, charts)
4. Adicione análises estatísticas avançadas
5. Exporte para outros formatos (PDF, HTML)









































