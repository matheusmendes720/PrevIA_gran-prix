"""
Create Cluster Visualizations
Generate Mermaid cluster diagrams for all dataset clusters
"""
import os
import sys
from pathlib import Path
import json
from typing import Dict, Any, List

# Add project root to path
project_root = Path(__file__).parent.parent.parent
os.chdir(project_root)
sys.path.insert(0, str(project_root))

from scripts.ml_market_intelligence.mermaid_templates import MermaidDiagramGenerator


class ClusterVisualizationGenerator:
    """Generate cluster visualizations for all dataset clusters"""
    
    def __init__(self):
        self.project_root = project_root
        self.output_dir = project_root / 'data' / 'ml_market_intelligence' / 'custom_reports' / 'cluster_visualizations'
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.mermaid_gen = MermaidDiagramGenerator()
    
    def load_all_phase_data(self) -> Dict[str, Any]:
        """Load data from all phases"""
        all_data = {}
        
        # Phase 1
        phase1_file = project_root / 'data' / 'ml_market_intelligence' / 'phase_1_mvp' / 'reports' / 'phase_1_mvp_enhanced_results.json'
        if phase1_file.exists():
            with open(phase1_file, 'r', encoding='utf-8') as f:
                all_data['phase_1'] = json.load(f)
        
        # Phase 2
        phase2_file = project_root / 'data' / 'ml_market_intelligence' / 'phase_2_expansion' / 'reports' / 'phase_2_expansion_results.json'
        if phase2_file.exists():
            with open(phase2_file, 'r', encoding='utf-8') as f:
                all_data['phase_2'] = json.load(f)
        
        # Phase 3
        phase3_file = project_root / 'data' / 'ml_market_intelligence' / 'phase_3_complete' / 'reports' / 'phase_3_complete_results.json'
        if phase3_file.exists():
            with open(phase3_file, 'r', encoding='utf-8') as f:
                all_data['phase_3'] = json.load(f)
        
        return all_data
    
    def extract_performance_clusters(self, all_data: Dict[str, Any]) -> Dict[str, List[str]]:
        """Extract datasets grouped by performance"""
        clusters = {
            'high': [],  # MAPE < 10%
            'medium': [],  # MAPE 10-20%
            'low': []  # MAPE > 20%
        }
        
        for phase_key, phase_data in all_data.items():
            datasets = phase_data.get('datasets', {})
            for name, data in datasets.items():
                if data.get('arima_status') == 'SUCCESS' and 'arima_metrics' in data:
                    mape = data['arima_metrics'].get('mape', 100)
                    dataset_name = name.replace('_', ' ').title()
                    
                    if mape < 10:
                        clusters['high'].append(dataset_name)
                    elif mape < 20:
                        clusters['medium'].append(dataset_name)
                    else:
                        clusters['low'].append(dataset_name)
        
        return clusters
    
    def extract_market_segment_clusters(self, all_data: Dict[str, Any]) -> Dict[str, List[str]]:
        """Extract datasets grouped by market segment"""
        clusters = {
            'Telecom': [],
            'Logistics': [],
            'IoT': [],
            'Supply Chain': [],
            'Other': []
        }
        
        for phase_key, phase_data in all_data.items():
            datasets = phase_data.get('datasets', {})
            for name, data in datasets.items():
                dataset_name = name.replace('_', ' ').title()
                
                name_lower = name.lower()
                if any(word in name_lower for word in ['telecom', 'network', 'broadband', 'operator']):
                    clusters['Telecom'].append(dataset_name)
                elif any(word in name_lower for word in ['logistics', 'warehouse', 'supply']):
                    clusters['Logistics'].append(dataset_name)
                elif 'iot' in name_lower:
                    clusters['IoT'].append(dataset_name)
                elif 'supply' in name_lower or 'chain' in name_lower:
                    clusters['Supply Chain'].append(dataset_name)
                else:
                    clusters['Other'].append(dataset_name)
        
        return clusters
    
    def extract_data_source_clusters(self, all_data: Dict[str, Any]) -> Dict[str, List[str]]:
        """Extract datasets grouped by data source"""
        clusters = {
            'ANATEL': [],
            'Kaggle': [],
            'Zenodo': [],
            'GitHub': [],
            'Brazilian Operators': [],
            'Other': []
        }
        
        for phase_key, phase_data in all_data.items():
            datasets = phase_data.get('datasets', {})
            for name, data in datasets.items():
                dataset_name = name.replace('_', ' ').title()
                name_lower = name.lower()
                
                if 'anatel' in name_lower:
                    clusters['ANATEL'].append(dataset_name)
                elif 'kaggle' in name_lower:
                    clusters['Kaggle'].append(dataset_name)
                elif 'zenodo' in name_lower:
                    clusters['Zenodo'].append(dataset_name)
                elif 'github' in name_lower:
                    clusters['GitHub'].append(dataset_name)
                elif 'brazilian' in name_lower:
                    clusters['Brazilian Operators'].append(dataset_name)
                else:
                    clusters['Other'].append(dataset_name)
        
        return clusters
    
    def generate_cluster_report(self) -> str:
        """Generate comprehensive cluster visualization report"""
        all_data = self.load_all_phase_data()
        
        performance_clusters = self.extract_performance_clusters(all_data)
        market_clusters = self.extract_market_segment_clusters(all_data)
        source_clusters = self.extract_data_source_clusters(all_data)
        
        # Generate Mermaid diagrams
        perf_diagram = self.mermaid_gen.generate_performance_cluster_diagram(performance_clusters)
        market_diagram = self.mermaid_gen.generate_dataset_cluster_network(market_clusters)
        source_diagram = self.mermaid_gen.generate_dataset_cluster_network(source_clusters)
        
        # Create report
        report = f"""# Dataset Cluster Visualizations

**Generated:** {Path(__file__).stat().st_mtime}

This report provides comprehensive cluster visualizations for all datasets in the ML Market Intelligence pipeline.

---

## Performance Clusters

Datasets grouped by forecasting performance (MAPE):

```mermaid
{perf_diagram}
```

### Cluster Statistics

- **High Performers (MAPE < 10%):** {len(performance_clusters['high'])} datasets
- **Medium Performers (MAPE 10-20%):** {len(performance_clusters['medium'])} datasets
- **Low Performers (MAPE > 20%):** {len(performance_clusters['low'])} datasets

---

## Market Segment Clusters

Datasets grouped by market segment:

```mermaid
{market_diagram}
```

### Segment Distribution

{chr(10).join(f"- **{segment}:** {len(datasets)} datasets" for segment, datasets in market_clusters.items() if datasets)}

---

## Data Source Clusters

Datasets grouped by data source:

```mermaid
{source_diagram}
```

### Source Distribution

{chr(10).join(f"- **{source}:** {len(datasets)} datasets" for source, datasets in source_clusters.items() if datasets)}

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
"""
        
        # Save report
        report_file = self.output_dir / 'cluster_visualizations_report.md'
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"✅ Cluster visualization report saved to: {report_file}")
        return str(report_file)


def main():
    """Main execution"""
    print("=" * 80)
    print("GENERATING CLUSTER VISUALIZATIONS")
    print("=" * 80)
    
    generator = ClusterVisualizationGenerator()
    report_path = generator.generate_cluster_report()
    
    print("\n" + "=" * 80)
    print("CLUSTER VISUALIZATIONS COMPLETE!")
    print("=" * 80)


if __name__ == '__main__':
    main()


