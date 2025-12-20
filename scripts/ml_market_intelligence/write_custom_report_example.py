"""
Example: How to Write Custom Technical Reports Manually
This script demonstrates how to create custom reports with your own content
"""
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
os.chdir(project_root)
sys.path.insert(0, str(project_root))

from scripts.ml_market_intelligence.custom_report_template import CustomReportWriter


def create_my_custom_report():
    """Example: Create your own custom report"""
    
    writer = CustomReportWriter()
    
    # Define your custom sections
    sections = [
        {
            'title': 'Resumo Executivo',
            'content': """
Este relatório apresenta uma análise detalhada do pipeline ML Market Intelligence,
incluindo performance dos modelos, qualidade dos dados e recomendações estratégicas.

**Objetivo:** Avaliar a eficácia do sistema de forecasting e identificar oportunidades
de melhoria para otimização de inventário e gestão de demanda.
            """
        },
        {
            'title': 'Análise de Performance dos Modelos',
            'content': [
                {
                    'type': 'table',
                    'data': [
                        {
                            'Modelo': 'ARIMA',
                            'Taxa de Sucesso': '100%',
                            'MAPE Médio': '12.79%',
                            'Status': '✅ Excelente'
                        },
                        {
                            'Modelo': 'Prophet',
                            'Taxa de Sucesso': '0%',
                            'MAPE Médio': 'N/A',
                            'Status': '⚠️ Problemas no Windows'
                        }
                    ]
                }
            ]
        },
        {
            'title': 'Top 5 Melhores Performances',
            'content': [
                {
                    'type': 'list',
                    'items': [
                        'brazilian_fiber_structured - MAPE: 0.00% (Perfeito!)',
                        'brazilian_operators_structured - MAPE: 1.54% (Excelente)',
                        'brazilian_iot_structured - MAPE: 2.86% (Excelente)',
                        'kaggle_cloud_supply_chain - MAPE: 9.48% (Muito Bom)',
                        'brazilian_demand_factors - MAPE: 10.55% (Bom)'
                    ]
                }
            ]
        },
        {
            'title': 'Análise de Inventário',
            'content': """
### Reorder Points Calculados

O sistema calculou reorder points para todos os datasets processados com sucesso,
utilizando métodos baseados em incerteza com nível de serviço de 95%.

**Método Utilizado:**
- Reorder Point = (Demanda Média Diária × Lead Time) + Safety Stock
- Safety Stock calculado considerando variabilidade da demanda
- Lead Time padrão: 14 dias
            """,
            'subsections': [
                {
                    'title': 'Insights Principais',
                    'content': """
- Safety stock representa em média 20-30% do reorder point
- Datasets com maior variabilidade requerem safety stock maior
- Otimização de lead time pode reduzir reorder points significativamente
                    """
                },
                {
                    'title': 'Oportunidades de Otimização',
                    'content': """
1. **Redução de Lead Time:** Negociar com fornecedores para reduzir lead time de 14 para 10 dias
2. **Previsão Melhorada:** Implementar ensemble models para reduzir variabilidade
3. **Análise ABC:** Classificar itens por criticidade e ajustar service levels
                    """
                }
            ]
        },
        {
            'title': 'Recomendações Estratégicas',
            'content': [
                {
                    'type': 'list',
                    'items': [
                        {
                            'type': 'code',
                            'language': 'text',
                            'code': 'PRIORIDADE ALTA:'
                        },
                        'Corrigir integração do Prophet no Windows (Docker/WSL)',
                        'Implementar monitoramento contínuo de accuracy',
                        'Automatizar retreinamento mensal dos modelos',
                        '',
                        {
                            'type': 'code',
                            'language': 'text',
                            'code': 'PRIORIDADE MÉDIA:'
                        },
                        'Desenvolver ensemble model (ARIMA + Prophet)',
                        'Adicionar auto-tuning de parâmetros ARIMA',
                        'Criar dashboard interativo para visualização',
                        '',
                        {
                            'type': 'code',
                            'language': 'text',
                            'code': 'PRIORIDADE BAIXA:'
                        },
                        'Expandir para processar todos os 48 datasets',
                        'Implementar API REST para forecasts',
                        'Adicionar versionamento de modelos'
                    ]
                }
            ]
        },
        {
            'title': 'Próximos Passos',
            'content': """
### Ações Imediatas (Próximas 2 Semanas)

1. **Resolver Prophet no Windows**
   - Configurar Docker container
   - Testar Prophet em ambiente isolado
   - Validar forecasts gerados

2. **Implementar Monitoramento**
   - Setup de logging estruturado
   - Dashboard básico de métricas
   - Alertas para degradação de performance

3. **Documentação**
   - Finalizar documentação técnica
   - Criar guias de uso
   - Preparar apresentação executiva

### Objetivos de Médio Prazo (1-3 Meses)

- Ensemble model funcionando
- Auto-tuning implementado
- Dashboard interativo completo
- API REST disponível

### Visão de Longo Prazo (3-6 Meses)

- Todos os 48 datasets processados
- Sistema em produção
- Monitoramento 24/7
- Retreinamento automático
            """
        }
    ]
    
    # Generate the report
    report_path = writer.write_custom_report(
        title="Relatório Técnico Customizado - ML Market Intelligence",
        sections=sections,
        author="Equipe ML Market Intelligence",
        version="1.0"
    )
    
    print(f"\n✅ Relatório customizado criado com sucesso!")
    print(f"📄 Arquivo: {report_path}")
    
    return report_path


def create_technical_deep_dive_report():
    """Example: Create a technical deep-dive report"""
    
    writer = CustomReportWriter()
    
    sections = [
        {
            'title': 'Análise Técnica Profunda',
            'content': """
Este relatório fornece uma análise técnica detalhada do pipeline ML Market Intelligence,
incluindo arquitetura, algoritmos, e otimizações implementadas.
            """
        },
        {
            'title': 'Arquitetura do Sistema',
            'content': [
                {
                    'type': 'code',
                    'language': 'text',
                    'code': '''
Pipeline ML Market Intelligence
├── Phase 0: Setup e Validação
├── Phase 1: MVP (8 datasets)
├── Phase 2: Expansão (9 datasets)
├── Phase 3: Completo (17 datasets)
├── Phase 4: Relatórios
└── Phase 5: Otimização
                    '''
                }
            ]
        },
        {
            'title': 'Algoritmos Implementados',
            'content': [
                {
                    'type': 'table',
                    'data': [
                        {
                            'Algoritmo': 'ARIMA',
                            'Tipo': 'Time Series Forecasting',
                            'Status': '✅ Funcionando',
                            'Performance': 'MAPE: 12.79%'
                        },
                        {
                            'Algoritmo': 'Prophet',
                            'Tipo': 'Time Series Forecasting',
                            'Status': '⚠️ Problemas Windows',
                            'Performance': 'N/A'
                        },
                        {
                            'Algoritmo': 'Reorder Point Calculator',
                            'Tipo': 'Inventory Management',
                            'Status': '✅ Funcionando',
                            'Performance': '100% sucesso'
                        }
                    ]
                }
            ]
        },
        {
            'title': 'Otimizações Implementadas',
            'content': [
                'Detecção inteligente de colunas de data e valor',
                'Validação robusta de dados antes do processamento',
                'Tratamento automático de duplicatas',
                'Agregação inteligente de dados temporais',
                'Fallback automático quando modelos falham'
            ]
        }
    ]
    
    report_path = writer.write_custom_report(
        title="Technical Deep-Dive Report",
        sections=sections,
        author="Technical Team",
        version="1.0"
    )
    
    return report_path


if __name__ == '__main__':
    print("=" * 80)
    print("EXEMPLOS DE RELATÓRIOS CUSTOMIZADOS")
    print("=" * 80)
    
    print("\n1. Criando relatório customizado em português...")
    create_my_custom_report()
    
    print("\n2. Criando relatório técnico profundo...")
    create_technical_deep_dive_report()
    
    print("\n" + "=" * 80)
    print("✅ TODOS OS EXEMPLOS GERADOS COM SUCESSO!")
    print("=" * 80)
    print("\n💡 Dica: Edite os scripts para criar seus próprios relatórios customizados!")









































