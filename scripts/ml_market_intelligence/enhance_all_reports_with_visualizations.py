"""
Enhance All Technical Reports with Integrated Visualizations
Adds plots and visualizations directly into technical briefs
"""
import os
import sys
from pathlib import Path
import json
from datetime import datetime
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
import re

# Add project root to path
project_root = Path(__file__).parent.parent.parent
os.chdir(project_root)
sys.path.insert(0, str(project_root))


class ReportEnhancer:
    """Enhance technical reports with integrated visualizations"""
    
    def __init__(self):
        self.project_root = project_root
        self.reports_dir = project_root / 'data' / 'ml_market_intelligence' / 'custom_reports'
        self.enhanced_dir = project_root / 'data' / 'ml_market_intelligence' / 'enhanced_reports'
        self.enhanced_dir.mkdir(parents=True, exist_ok=True)
        
        # Find all visualization directories
        self.viz_dirs = {
            'deep_analysis': project_root / 'data' / 'ml_market_intelligence' / 'custom_reports' / 'deep_analysis' / 'visualizations',
            'advanced_analysis': project_root / 'data' / 'ml_market_intelligence' / 'custom_reports' / 'advanced_analysis' / 'visualizations',
            'data_storytelling': project_root / 'data' / 'ml_market_intelligence' / 'data_storytelling' / 'visualizations',
        }
    
    def find_all_reports(self) -> List[Path]:
        """Find all markdown reports"""
        reports = []
        
        # Search in custom_reports directory
        for report_file in self.reports_dir.rglob('*.md'):
            if 'index' not in report_file.name.lower() and 'guide' not in report_file.name.lower():
                reports.append(report_file)
        
        return reports
    
    def find_relevant_visualizations(self, report_path: Path) -> List[Path]:
        """Find relevant visualizations for a report"""
        relevant_viz = []
        report_name = report_path.stem.lower()
        
        # Search in all visualization directories
        for viz_dir_name, viz_dir in self.viz_dirs.items():
            if viz_dir.exists():
                for viz_file in viz_dir.glob('*.png'):
                    viz_name = viz_file.stem.lower()
                    
                    # Match by keywords
                    if any(keyword in viz_name for keyword in ['phase_1', 'phase_2', 'phase_3', 'cross', 'temporal', 'predictive']):
                        if any(keyword in report_name for keyword in ['phase_1', 'phase_2', 'phase_3', 'cross', 'temporal', 'predictive']):
                            relevant_viz.append(viz_file)
                    elif 'mape' in viz_name or 'r2' in viz_name or 'correlation' in viz_name:
                        if 'deep' in report_name or 'statistical' in report_name:
                            relevant_viz.append(viz_file)
        
        return relevant_viz[:5]  # Limit to 5 most relevant
    
    def enhance_report_with_visualizations(self, report_path: Path) -> Optional[Path]:
        """Enhance a report by adding visualizations"""
        print(f"\n📝 Enhancing: {report_path.name}")
        
        try:
            # Read original report
            with open(report_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Find relevant visualizations
            relevant_viz = self.find_relevant_visualizations(report_path)
            
            if not relevant_viz:
                print(f"  ⚠ No relevant visualizations found")
                return None
            
            # Find insertion point (after first major section or before "Visualizations" section)
            insertion_point = None
            
            # Check if "Visualizations" section already exists
            viz_section_match = re.search(r'##?\s*Visualizations?', content, re.IGNORECASE)
            if viz_section_match:
                insertion_point = viz_section_match.start()
            else:
                # Find end of first major section
                first_section_match = re.search(r'##\s+\d+\.\s+[^\n]+\n\n', content)
                if first_section_match:
                    # Find end of that section (next ## or end of content)
                    next_section = re.search(r'\n##\s+', content[first_section_match.end():])
                    if next_section:
                        insertion_point = first_section_match.end() + next_section.start()
                    else:
                        insertion_point = len(content)
            
            if insertion_point is None:
                insertion_point = len(content) // 2  # Middle of document as fallback
            
            # Build visualization section
            viz_section = "\n\n## 📊 Integrated Visualizations\n\n"
            viz_section += "*The following visualizations provide visual context to the analysis above.*\n\n"
            
            for viz_path in relevant_viz:
                rel_path = viz_path.relative_to(self.project_root)
                viz_title = viz_path.stem.replace('_', ' ').title()
                viz_section += f"### {viz_title}\n\n"
                viz_section += f"![{viz_title}]({rel_path})\n\n"
                viz_section += f"*{self._generate_viz_description(viz_path)}*\n\n"
            
            # Insert visualizations
            enhanced_content = content[:insertion_point] + viz_section + content[insertion_point:]
            
            # Add enhancement note at the top
            enhancement_note = f"\n> **📊 Enhanced Report** - This report has been enhanced with integrated visualizations for better data storytelling.\n> **Enhanced:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            
            # Find title line
            title_match = re.search(r'^#\s+[^\n]+\n', enhanced_content, re.MULTILINE)
            if title_match:
                enhanced_content = enhanced_content[:title_match.end()] + enhancement_note + enhanced_content[title_match.end():]
            
            # Save enhanced report
            relative_path = report_path.relative_to(self.reports_dir)
            enhanced_path = self.enhanced_dir / relative_path
            enhanced_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(enhanced_path, 'w', encoding='utf-8') as f:
                f.write(enhanced_content)
            
            print(f"  ✅ Enhanced report saved: {enhanced_path}")
            return enhanced_path
            
        except Exception as e:
            print(f"  ⚠ Error enhancing report: {e}")
            return None
    
    def _generate_viz_description(self, viz_path: Path) -> str:
        """Generate description for a visualization"""
        viz_name = viz_path.stem.lower()
        
        descriptions = {
            'mape': 'Distribution of Mean Absolute Percentage Error showing forecast accuracy across datasets.',
            'r2': 'Distribution of R² scores indicating model fit quality.',
            'correlation': 'Correlation matrix showing relationships between different performance metrics.',
            'temporal': 'Temporal trends showing how performance evolves across phases.',
            'predictive': 'Predictive analysis showing forecasted future performance based on historical trends.',
            'cross_phase': 'Cross-phase comparison showing performance differences between pipeline phases.',
            'clustering': 'Performance clustering showing how datasets group by similar characteristics.',
        }
        
        for key, desc in descriptions.items():
            if key in viz_name:
                return desc
        
        return 'Visual representation of key metrics and insights from the analysis.'
    
    def enhance_all_reports(self):
        """Enhance all reports with visualizations"""
        print("=" * 80)
        print("ENHANCING ALL REPORTS WITH VISUALIZATIONS")
        print("=" * 80)
        
        reports = self.find_all_reports()
        print(f"\nFound {len(reports)} reports to enhance")
        
        enhanced = []
        for report_path in reports:
            enhanced_path = self.enhance_report_with_visualizations(report_path)
            if enhanced_path:
                enhanced.append(enhanced_path)
        
        print("\n" + "=" * 80)
        print("REPORT ENHANCEMENT COMPLETE")
        print("=" * 80)
        print(f"✓ Enhanced {len(enhanced)} reports")
        print(f"✓ Enhanced reports saved to: {self.enhanced_dir}")
        
        return enhanced


if __name__ == '__main__':
    enhancer = ReportEnhancer()
    enhancer.enhance_all_reports()









































