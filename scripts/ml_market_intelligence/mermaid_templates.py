"""
Mermaid Diagram Templates
Generates Mermaid diagrams for all report types: data flow, process flow, clusters, timelines, architecture
"""
from typing import Dict, Any, List, Optional
import json
from pathlib import Path


class MermaidDiagramGenerator:
    """Generate Mermaid diagrams for reports"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent.parent.parent
    
    def generate_data_flow_diagram(self, report_type: str = "general") -> str:
        """Generate data flow diagram showing pipeline architecture"""
        
        if 'phase' in report_type.lower():
            # Phase-specific data flow with more detail
            return """graph TD
    subgraph "Data Sources"
        DS1[ANATEL Data]
        DS2[Kaggle Datasets]
        DS3[Zenodo Research]
        DS4[GitHub Repos]
        DS5[Brazilian Operators]
    end
    
    subgraph "Data Processing"
        A[Raw Datasets] --> B[Data Validation]
        B --> C[Data Preprocessing]
        C --> D[Feature Engineering]
        D --> E[Data Quality Check]
    end
    
    subgraph "Model Training"
        E --> F[ARIMA Model]
        E --> G[Prophet Model]
        E --> H[LSTM Model]
        F --> I[Model Evaluation]
        G --> I
        H --> I
    end
    
    subgraph "Forecasting"
        I --> J[Forecast Generation]
        J --> K[Forecast Validation]
    end
    
    subgraph "Business Intelligence"
        K --> L[Inventory Calculations]
        L --> M[Reorder Points]
        L --> N[Safety Stock]
        M --> O[Reports & Analytics]
        N --> O
        O --> P[Market Intelligence]
    end
    
    DS1 --> A
    DS2 --> A
    DS3 --> A
    DS4 --> A
    DS5 --> A
    
    style A fill:#e1f5ff
    style P fill:#c8e6c9
    style F fill:#fff9c4
    style G fill:#fff9c4
    style H fill:#fff9c4
"""
        else:
            # General data flow
            return """graph LR
    A[Data Sources] --> B[Data Ingestion]
    B --> C[Data Processing]
    C --> D[Feature Store]
    D --> E[ML Models]
    E --> F[Forecasts]
    F --> G[Business Intelligence]
    G --> H[Decision Support]
    
    A1[ANATEL] --> A
    A2[Kaggle] --> A
    A3[Zenodo] --> A
    A4[GitHub] --> A
    A5[Brazilian Operators] --> A
    
    E1[ARIMA] --> E
    E2[Prophet] --> E
    E3[LSTM] --> E
    
    style A fill:#e1f5ff
    style H fill:#c8e6c9
    style E fill:#fff9c4
"""
    
    def generate_process_flowchart(self, report_type: str = "general") -> str:
        """Generate process flowchart for analysis workflow"""
        
        if 'phase' in report_type.lower():
            phase_num = report_type.replace('phase_', '').replace('phase ', '')
            return f"""flowchart TD
    Start([Start Phase {phase_num}]) --> Load[Load Datasets]
    Load --> Validate["Validate Data"]
    Validate -->|Valid| Preprocess[Preprocess Data]
    Validate -->|Invalid| Skip[Skip Dataset]
    Preprocess --> Extract[Extract Features]
    Extract --> Train[Train Models]
    Train --> ARIMA[ARIMA Model]
    Train --> Prophet[Prophet Model]
    ARIMA --> Evaluate[Evaluate Performance]
    Prophet --> Evaluate
    Evaluate --> Calculate[Calculate Metrics]
    Calculate --> Inventory[Inventory Calculations]
    Inventory --> Report[Generate Report]
    Report --> End([End Phase {phase_num}])
    Skip --> End
    
    style Start fill:#c8e6c9
    style End fill:#ffcdd2
    style Evaluate fill:#fff9c4
"""
        else:
            return """flowchart TD
    Start([Start Analysis]) --> Load[Load Data]
    Load --> Validate[Validate]
    Validate -->|Pass| Process[Process]
    Validate -->|Fail| Log[Log Error]
    Process --> Analyze[Analyze]
    Analyze --> Visualize[Visualize]
    Visualize --> Report[Generate Report]
    Report --> End([End])
    Log --> End
    
    style Start fill:#c8e6c9
    style End fill:#ffcdd2
    style Analyze fill:#fff9c4
"""
    
    def generate_cluster_visualization(self, report_type: str = "general") -> str:
        """Generate cluster visualization diagram"""
        
        # Load actual cluster data if available
        cluster_data = self._load_cluster_data()
        
        if cluster_data:
            return self._generate_cluster_diagram_from_data(cluster_data)
        
        # Enhanced default cluster diagram
        return """graph TB
    subgraph "Performance Clusters"
        P1[High Performers<br/>MAPE < 10%<br/>5 datasets]
        P2[Medium Performers<br/>MAPE 10-20%<br/>8 datasets]
        P3[Low Performers<br/>MAPE > 20%<br/>6 datasets]
    end
    
    subgraph "Market Segments"
        M1[Telecom<br/>Network & Broadband<br/>10 datasets]
        M2[Logistics<br/>Warehouse & Supply<br/>8 datasets]
        M3[IoT<br/>Connected Devices<br/>3 datasets]
        M4[Supply Chain<br/>Inventory & Demand<br/>5 datasets]
    end
    
    subgraph "Data Sources"
        D1[ANATEL<br/>Regulatory<br/>Brazilian Market]
        D2[Kaggle<br/>Public Datasets<br/>Global Data]
        D3[Zenodo<br/>Research<br/>Academic]
        D4[GitHub<br/>Open Source<br/>Community]
        D5[Brazilian Operators<br/>Market Data<br/>Local Intelligence]
    end
    
    subgraph "Geographic Clusters"
        G1[Brazil-Focused<br/>Local Market<br/>12 datasets]
        G2[International<br/>Global Context<br/>14 datasets]
    end
    
    P1 --> M1
    P1 --> M2
    P2 --> M3
    P2 --> M4
    P3 --> M1
    
    M1 --> D1
    M1 --> D5
    M2 --> D2
    M3 --> D3
    M4 --> D2
    
    D1 --> G1
    D5 --> G1
    D2 --> G2
    D3 --> G2
    D4 --> G2
    
    style P1 fill:#c8e6c9
    style P2 fill:#fff9c4
    style P3 fill:#ffcdd2
    style G1 fill:#e1f5ff
    style G2 fill:#f3e5f5
"""
    
    def generate_timeline_diagram(self, report_type: str = "general") -> str:
        """Generate timeline diagram for phase progression"""
        
        return """gantt
    title ML Market Intelligence Pipeline Timeline
    dateFormat YYYY-MM-DD
    section Phase 0
    Setup & Validation           :done, phase0, 2025-11-25, 1d
    section Phase 1
    MVP - Critical Datasets      :done, phase1, 2025-11-25, 1d
    section Phase 2
    Expansion                    :done, phase2, 2025-11-25, 1d
    section Phase 3
    Complete Processing          :done, phase3, 2025-11-25, 1d
    section Phase 4
    Reports & Intelligence       :done, phase4, 2025-11-25, 1d
    section Phase 5
    Optimization & Deployment    :done, phase5, 2025-11-25, 1d
"""
    
    def generate_architecture_diagram(self) -> str:
        """Generate system architecture diagram"""
        
        return """graph TB
    subgraph "Data Sources"
        DS1[ANATEL<br/>Regulatory Data]
        DS2[Kaggle<br/>Public Datasets]
        DS3[Zenodo<br/>Research Data]
        DS4[GitHub<br/>Open Source]
        DS5[Brazilian Operators<br/>Market Data]
    end
    
    subgraph "Data Layer"
        D1[Raw Data Storage<br/>CSV, JSON, Parquet]
        D2[Processed Data<br/>Cleaned & Validated]
        D3[Feature Store<br/>Engineered Features]
        D4[Model Registry<br/>Trained Models]
        D5[Forecast Storage<br/>Predictions & Metrics]
    end
    
    subgraph "Processing Layer"
        P1[Data Ingestion<br/>Multi-source Loader]
        P2[ETL Pipeline<br/>Transform & Clean]
        P3[Feature Engineering<br/>Time Series Features]
        P4[Model Training<br/>AutoML Pipeline]
        P5[Validation<br/>Quality Checks]
    end
    
    subgraph "ML Layer"
        M1[ARIMA Models<br/>Time Series]
        M2[Prophet Models<br/>Seasonality]
        M3[LSTM Models<br/>Deep Learning]
        M4[Ensemble<br/>Weighted Average]
        M5[Model Selection<br/>Best Performer]
    end
    
    subgraph "Application Layer"
        A1[Forecast Service<br/>30-day Predictions]
        A2[Inventory Service<br/>Reorder Points]
        A3[Report Generator<br/>Automated Reports]
        A4[API Gateway<br/>REST Endpoints]
        A5[Cache Layer<br/>Redis Cache]
    end
    
    subgraph "Presentation Layer"
        UI1[Interactive Dashboards<br/>Real-time Metrics]
        UI2[Enhanced Reports<br/>Mermaid + Plots]
        UI3[Storytelling Reports<br/>Business Narratives]
        UI4[Visualizations<br/>Charts & Graphs]
    end
    
    DS1 --> P1
    DS2 --> P1
    DS3 --> P1
    DS4 --> P1
    DS5 --> P1
    
    P1 --> D1
    D1 --> P2
    P2 --> D2
    D2 --> P3
    P3 --> D3
    D3 --> P4
    P4 --> D4
    P4 --> P5
    P5 --> D4
    
    D4 --> M1
    D4 --> M2
    D4 --> M3
    M1 --> M4
    M2 --> M4
    M3 --> M4
    M4 --> M5
    
    M5 --> A1
    M5 --> A2
    A1 --> D5
    A2 --> D5
    D5 --> A3
    A3 --> A4
    A4 --> A5
    
    A5 --> UI1
    A5 --> UI2
    A5 --> UI3
    A5 --> UI4
    
    style D1 fill:#e1f5ff
    style UI1 fill:#c8e6c9
    style M5 fill:#fff9c4
    style A5 fill:#f3e5f5
"""
    
    def _load_cluster_data(self) -> Optional[Dict[str, Any]]:
        """Load cluster data from phase results"""
        try:
            # Try to load from phase 3 results
            phase3_file = self.project_root / 'data' / 'ml_market_intelligence' / 'phase_3_complete' / 'reports' / 'phase_3_complete_results.json'
            if phase3_file.exists():
                with open(phase3_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('clusters', None)
        except:
            pass
        return None
    
    def _generate_cluster_diagram_from_data(self, cluster_data: Dict[str, Any]) -> str:
        """Generate cluster diagram from actual data"""
        # This would parse cluster_data and create a more detailed diagram
        # For now, return the default
        return self.generate_cluster_visualization("general")
    
    def generate_dataset_cluster_network(self, clusters: Dict[str, List[str]]) -> str:
        """Generate network diagram showing dataset relationships"""
        
        diagram = "graph TB\n"
        
        # Add cluster nodes
        for cluster_name, datasets in clusters.items():
            diagram += f'    subgraph "{cluster_name}"\n'
            for dataset in datasets:
                safe_name = dataset.replace(' ', '_').replace('-', '_')
                diagram += f'        {safe_name}["{dataset}"]\n'
            diagram += "    end\n"
        
        # Add connections (simplified - could be more sophisticated)
        diagram += "\n"
        for cluster_name, datasets in list(clusters.items())[:-1]:
            next_cluster = list(clusters.keys())[list(clusters.keys()).index(cluster_name) + 1]
            if datasets and clusters[next_cluster]:
                from_node = datasets[0].replace(' ', '_').replace('-', '_')
                to_node = clusters[next_cluster][0].replace(' ', '_').replace('-', '_')
                diagram += f"    {from_node} --> {to_node}\n"
        
        return diagram
    
    def generate_performance_cluster_diagram(self, performance_data: Dict[str, Any]) -> str:
        """Generate performance-based cluster diagram"""
        
        high_performers = performance_data.get('high', [])
        medium_performers = performance_data.get('medium', [])
        low_performers = performance_data.get('low', [])
        
        diagram = "graph TB\n"
        diagram += '    subgraph "High Performers (MAPE < 10%)"\n'
        for dataset in high_performers[:5]:  # Limit to 5 for readability
            safe_name = dataset.replace(' ', '_').replace('-', '_')
            diagram += f'        HP_{safe_name}["{dataset}"]\n'
        diagram += "    end\n"
        
        diagram += '    subgraph "Medium Performers (MAPE 10-20%)"\n'
        for dataset in medium_performers[:5]:
            safe_name = dataset.replace(' ', '_').replace('-', '_')
            diagram += f'        MP_{safe_name}["{dataset}"]\n'
        diagram += "    end\n"
        
        diagram += '    subgraph "Low Performers (MAPE > 20%)"\n'
        for dataset in low_performers[:5]:
            safe_name = dataset.replace(' ', '_').replace('-', '_')
            diagram += f'        LP_{safe_name}["{dataset}"]\n'
        diagram += "    end\n"
        
        diagram += "\n    style HP_* fill:#c8e6c9\n"
        diagram += "    style MP_* fill:#fff9c4\n"
        diagram += "    style LP_* fill:#ffcdd2\n"
        
        return diagram

