"""
Create Enhancement Index
Generate comprehensive index document listing all enhanced reports and storytelling versions
"""
import os
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict

# Add project root to path
project_root = Path(__file__).parent.parent.parent
os.chdir(project_root)
sys.path.insert(0, str(project_root))


class EnhancementIndexGenerator:
    """Generate comprehensive index of all enhanced reports"""
    
    def __init__(self):
        self.project_root = project_root
        self.base_reports_dir = project_root / 'data' / 'ml_market_intelligence' / 'custom_reports'
        self.enhanced_dir = self.base_reports_dir / 'enhanced'
        self.storytelling_dir = self.base_reports_dir / 'storytelling'
        self.output_file = self.base_reports_dir / 'ENHANCED_REPORTS_INDEX.md'
    
    def scan_reports(self) -> Dict[str, List[Dict[str, str]]]:
        """Scan all enhanced and storytelling reports"""
        reports = {
            'enhanced': {
                'phase_specific': [],
                'thematic': [],
                'deep_analysis': [],
                'advanced_analysis': [],
                'custom': []
            },
            'storytelling': {
                'phase_specific': [],
                'thematic': [],
                'deep_analysis': [],
                'advanced_analysis': [],
                'custom': []
            }
        }
        
        # Scan enhanced reports
        if self.enhanced_dir.exists():
            for category_dir in self.enhanced_dir.iterdir():
                if category_dir.is_dir():
                    category = category_dir.name
                    if category in reports['enhanced']:
                        for report_file in category_dir.glob('*.md'):
                            reports['enhanced'][category].append({
                                'name': report_file.stem,
                                'path': str(report_file.relative_to(self.base_reports_dir)),
                                'size': report_file.stat().st_size
                            })
        
        # Scan storytelling reports
        if self.storytelling_dir.exists():
            for category_dir in self.storytelling_dir.iterdir():
                if category_dir.is_dir():
                    category = category_dir.name
                    if category in reports['storytelling']:
                        for report_file in category_dir.glob('*.md'):
                            reports['storytelling'][category].append({
                                'name': report_file.stem,
                                'path': str(report_file.relative_to(self.base_reports_dir)),
                                'size': report_file.stat().st_size
                            })
        
        return reports
    
    def generate_index(self) -> str:
        """Generate comprehensive index markdown"""
        reports = self.scan_reports()
        
        index = f"""# Enhanced Reports Index

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

This index provides a comprehensive listing of all enhanced reports and storytelling versions generated for the ML Market Intelligence pipeline.

---

## Overview

All reports have been enhanced with:
- ✅ **Mermaid Diagrams:** Data flow, process flow, clusters, timelines, and architecture diagrams
- ✅ **Embedded Plots:** All visualizations embedded as base64-encoded images
- ✅ **Data Storytelling:** Narrative versions that translate technical intelligence into engaging stories

---

## Enhanced Reports

Enhanced reports include all original content plus Mermaid diagrams and embedded visualizations.

### Phase-Specific Reports

"""
        
        # Enhanced phase-specific
        if reports['enhanced']['phase_specific']:
            for report in sorted(reports['enhanced']['phase_specific'], key=lambda x: x['name']):
                index += f"- [{report['name']}]({report['path']}) ({report['size']:,} bytes)\n"
        else:
            index += "*No phase-specific enhanced reports found*\n"
        
        index += "\n### Thematic Reports\n\n"
        if reports['enhanced']['thematic']:
            for report in sorted(reports['enhanced']['thematic'], key=lambda x: x['name']):
                index += f"- [{report['name']}]({report['path']}) ({report['size']:,} bytes)\n"
        else:
            index += "*No thematic enhanced reports found*\n"
        
        index += "\n### Deep Analysis Reports\n\n"
        if reports['enhanced']['deep_analysis']:
            for report in sorted(reports['enhanced']['deep_analysis'], key=lambda x: x['name']):
                index += f"- [{report['name']}]({report['path']}) ({report['size']:,} bytes)\n"
        else:
            index += "*No deep analysis enhanced reports found*\n"
        
        index += "\n### Advanced Analysis Reports\n\n"
        if reports['enhanced']['advanced_analysis']:
            for report in sorted(reports['enhanced']['advanced_analysis'], key=lambda x: x['name']):
                index += f"- [{report['name']}]({report['path']}) ({report['size']:,} bytes)\n"
        else:
            index += "*No advanced analysis enhanced reports found*\n"
        
        index += "\n### Custom Reports\n\n"
        if reports['enhanced']['custom']:
            for report in sorted(reports['enhanced']['custom'], key=lambda x: x['name']):
                index += f"- [{report['name']}]({report['path']}) ({report['size']:,} bytes)\n"
        else:
            index += "*No custom enhanced reports found*\n"
        
        index += "\n---\n\n## Storytelling Reports\n\n"
        index += "Storytelling reports transform technical content into engaging narratives with business context.\n\n"
        
        index += "### Phase-Specific Storytelling\n\n"
        if reports['storytelling']['phase_specific']:
            for report in sorted(reports['storytelling']['phase_specific'], key=lambda x: x['name']):
                index += f"- [{report['name']}]({report['path']}) ({report['size']:,} bytes)\n"
        else:
            index += "*No phase-specific storytelling reports found*\n"
        
        index += "\n### Thematic Storytelling\n\n"
        if reports['storytelling']['thematic']:
            for report in sorted(reports['storytelling']['thematic'], key=lambda x: x['name']):
                index += f"- [{report['name']}]({report['path']}) ({report['size']:,} bytes)\n"
        else:
            index += "*No thematic storytelling reports found*\n"
        
        index += "\n### Deep Analysis Storytelling\n\n"
        if reports['storytelling']['deep_analysis']:
            for report in sorted(reports['storytelling']['deep_analysis'], key=lambda x: x['name']):
                index += f"- [{report['name']}]({report['path']}) ({report['size']:,} bytes)\n"
        else:
            index += "*No deep analysis storytelling reports found*\n"
        
        index += "\n### Advanced Analysis Storytelling\n\n"
        if reports['storytelling']['advanced_analysis']:
            for report in sorted(reports['storytelling']['advanced_analysis'], key=lambda x: x['name']):
                index += f"- [{report['name']}]({report['path']}) ({report['size']:,} bytes)\n"
        else:
            index += "*No advanced analysis storytelling reports found*\n"
        
        index += "\n### Custom Storytelling\n\n"
        if reports['storytelling']['custom']:
            for report in sorted(reports['storytelling']['custom'], key=lambda x: x['name']):
                index += f"- [{report['name']}]({report['path']}) ({report['size']:,} bytes)\n"
        else:
            index += "*No custom storytelling reports found*\n"
        
        # Statistics
        total_enhanced = sum(len(reports['enhanced'][cat]) for cat in reports['enhanced'])
        total_storytelling = sum(len(reports['storytelling'][cat]) for cat in reports['storytelling'])
        
        index += f"""
---

## Statistics

- **Total Enhanced Reports:** {total_enhanced}
- **Total Storytelling Reports:** {total_storytelling}
- **Total Reports:** {total_enhanced + total_storytelling}

### By Category

#### Enhanced Reports
- Phase-Specific: {len(reports['enhanced']['phase_specific'])}
- Thematic: {len(reports['enhanced']['thematic'])}
- Deep Analysis: {len(reports['enhanced']['deep_analysis'])}
- Advanced Analysis: {len(reports['enhanced']['advanced_analysis'])}
- Custom: {len(reports['enhanced']['custom'])}

#### Storytelling Reports
- Phase-Specific: {len(reports['storytelling']['phase_specific'])}
- Thematic: {len(reports['storytelling']['thematic'])}
- Deep Analysis: {len(reports['storytelling']['deep_analysis'])}
- Advanced Analysis: {len(reports['storytelling']['advanced_analysis'])}
- Custom: {len(reports['storytelling']['custom'])}

---

## Mermaid Diagram Types

All enhanced reports include the following Mermaid diagram types:

1. **Data Flow Diagrams** - Show how data moves through the pipeline
2. **Process Flowcharts** - Illustrate analysis workflows
3. **Cluster Visualizations** - Display dataset relationships and groupings
4. **Timeline Diagrams** - Show phase progression and temporal aspects
5. **Architecture Diagrams** - Depict system and component architecture

---

## Embedded Visualizations

All plots and charts are embedded as base64-encoded images, making reports self-contained:
- MAPE Distribution charts
- R² Distribution charts
- Correlation Heatmaps
- Performance Comparison charts
- Dataset Performance Ranking
- Metrics Correlation charts
- Cross-phase Comparison charts
- Temporal Trends charts
- Predictive Analysis charts

---

## Usage

### Viewing Enhanced Reports

Enhanced reports can be viewed in any Markdown viewer that supports:
- Mermaid diagrams (GitHub, GitLab, VS Code with extensions)
- Base64-encoded images

### Viewing Storytelling Reports

Storytelling reports are designed for:
- Executive presentations
- Business stakeholders
- Non-technical audiences
- Strategic planning sessions

---

## File Locations

- **Enhanced Reports:** `data/ml_market_intelligence/custom_reports/enhanced/`
- **Storytelling Reports:** `data/ml_market_intelligence/custom_reports/storytelling/`
- **Original Reports:** `data/ml_market_intelligence/custom_reports/`

---

**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        
        return index
    
    def save_index(self) -> str:
        """Generate and save the index"""
        index_content = self.generate_index()
        
        with open(self.output_file, 'w', encoding='utf-8') as f:
            f.write(index_content)
        
        print(f"[OK] Enhancement index saved to: {self.output_file}")
        return str(self.output_file)


def main():
    """Main execution"""
    print("=" * 80)
    print("GENERATING ENHANCEMENT INDEX")
    print("=" * 80)
    
    generator = EnhancementIndexGenerator()
    index_path = generator.save_index()
    
    print("\n" + "=" * 80)
    print("ENHANCEMENT INDEX COMPLETE!")
    print("=" * 80)
    print(f"\n[FILE] Index saved to: {index_path}")


if __name__ == '__main__':
    main()


