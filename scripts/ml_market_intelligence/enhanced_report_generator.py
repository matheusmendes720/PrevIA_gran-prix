"""
Enhanced Report Generator
Main module for enhancing ML Market Intelligence reports with Mermaid diagrams,
base64-embedded plots, and data storytelling narratives.
"""
import os
import sys
from pathlib import Path
import json
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
import base64
import re

# Add project root to path
project_root = Path(__file__).parent.parent.parent
os.chdir(project_root)
sys.path.insert(0, str(project_root))

from scripts.ml_market_intelligence.mermaid_templates import MermaidDiagramGenerator
from scripts.ml_market_intelligence.plot_embedder import PlotEmbedder
from scripts.ml_market_intelligence.storytelling_templates import StorytellingTransformer
try:
    from scripts.ml_market_intelligence.business_metrics import BusinessMetricsSystem
except ImportError:
    BusinessMetricsSystem = None
from scripts.ml_market_intelligence.business_metrics import BusinessMetricsSystem


class EnhancedReportGenerator:
    """Generate enhanced reports with Mermaid diagrams, embedded plots, and storytelling"""
    
    def __init__(self):
        self.project_root = project_root
        self.base_reports_dir = project_root / 'data' / 'ml_market_intelligence' / 'custom_reports'
        self.enhanced_dir = self.base_reports_dir / 'enhanced'
        self.storytelling_dir = self.base_reports_dir / 'storytelling'
        
        # Create output directories
        self.enhanced_dir.mkdir(parents=True, exist_ok=True)
        self.storytelling_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize sub-modules
        self.mermaid_gen = MermaidDiagramGenerator()
        self.plot_embedder = PlotEmbedder()
        self.storyteller = StorytellingTransformer()
        self.business_metrics = BusinessMetricsSystem() if BusinessMetricsSystem else None
        
        # Visualization directories
        self.viz_dirs = [
            project_root / 'data' / 'ml_market_intelligence' / 'phase_4_reports' / 'visualizations',
            project_root / 'data' / 'ml_market_intelligence' / 'custom_reports' / 'deep_analysis' / 'visualizations',
            project_root / 'data' / 'ml_market_intelligence' / 'custom_reports' / 'advanced_analysis' / 'visualizations'
        ]
    
    def load_report(self, report_path: Path) -> str:
        """Load existing report markdown file"""
        if not report_path.exists():
            raise FileNotFoundError(f"Report not found: {report_path}")
        
        with open(report_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def enhance_report(self, 
                      report_path: Path,
                      report_type: str,
                      report_category: str = "general") -> Tuple[str, str]:
        """
        Enhance a report with Mermaid diagrams, embedded plots, and storytelling
        
        Args:
            report_path: Path to original report
            report_type: Type of report (phase_0, phase_1, arima, etc.)
            report_category: Category (phase_specific, thematic, deep_analysis, advanced_analysis)
        
        Returns:
            Tuple of (enhanced_content, storytelling_content)
        """
        # Load original report
        original_content = self.load_report(report_path)
        
        # Generate appropriate Mermaid diagrams
        diagrams = self._generate_diagrams_for_report(report_type, report_category)
        
        # Find and embed relevant plots
        plots_embedded = self._embed_plots_for_report(report_type, report_category)
        
        # Build enhanced content
        enhanced_content = self._build_enhanced_content(
            original_content, diagrams, plots_embedded, report_type, report_category
        )
        
        # Build storytelling content
        storytelling_content = self._build_storytelling_content(
            original_content, diagrams, plots_embedded, report_type, report_category
        )
        
        return enhanced_content, storytelling_content
    
    def _generate_diagrams_for_report(self, report_type: str, category: str) -> Dict[str, str]:
        """Generate appropriate Mermaid diagrams for the report"""
        diagrams = {}
        
        # Data flow diagram (always include)
        diagrams['data_flow'] = self.mermaid_gen.generate_data_flow_diagram(report_type)
        
        # Process flowchart (always include)
        diagrams['process_flow'] = self.mermaid_gen.generate_process_flowchart(report_type)
        
        # Timeline diagram (for phase reports)
        if 'phase' in report_type.lower():
            diagrams['timeline'] = self.mermaid_gen.generate_timeline_diagram(report_type)
        
        # Cluster visualization (for analysis reports)
        if category in ['deep_analysis', 'advanced_analysis']:
            diagrams['clusters'] = self.mermaid_gen.generate_cluster_visualization(report_type)
        
        # Architecture diagram (for technical reports and all phase reports)
        if 'technical' in report_type.lower() or 'comprehensive' in report_type.lower() or 'phase' in report_type.lower():
            diagrams['architecture'] = self.mermaid_gen.generate_architecture_diagram()
        
        # Add cluster visualization for all reports (enhanced)
        if category not in ['deep_analysis', 'advanced_analysis']:
            diagrams['clusters'] = self.mermaid_gen.generate_cluster_visualization(report_type)
        
        return diagrams
    
    def _embed_plots_for_report(self, report_type: str, category: str) -> Dict[str, str]:
        """Find and embed relevant plots for the report"""
        embedded_plots = {}
        
        # Search for relevant plots in visualization directories
        plot_patterns = self._get_plot_patterns_for_report(report_type, category)
        
        for viz_dir in self.viz_dirs:
            if not viz_dir.exists():
                continue
            
            for plot_file in viz_dir.glob('*.png'):
                plot_name = plot_file.stem.lower()
                
                # Check if plot matches any pattern
                for pattern_name, patterns in plot_patterns.items():
                    if any(pattern in plot_name for pattern in patterns):
                        if pattern_name not in embedded_plots:
                            embedded_plots[pattern_name] = self.plot_embedder.embed_plot(plot_file)
        
        return embedded_plots
    
    def _get_plot_patterns_for_report(self, report_type: str, category: str) -> Dict[str, List[str]]:
        """Get plot name patterns relevant to the report"""
        patterns = {}
        
        # Common patterns
        if 'phase' in report_type.lower():
            phase_num = re.search(r'phase[_\s]?(\d)', report_type.lower())
            if phase_num:
                phase = phase_num.group(1)
                patterns['mape_distribution'] = [f'phase_{phase}_mape', f'phase{phase}mape']
                patterns['correlation'] = [f'phase_{phase}_correlation', f'phase{phase}correlation']
                patterns['r2_distribution'] = [f'phase_{phase}_r2', f'phase{phase}r2']
        
        if category == 'deep_analysis':
            patterns['cross_phase'] = ['cross_phase', 'crossphase']
            patterns['comparison'] = ['comparison', 'compare']
        
        if category == 'advanced_analysis':
            patterns['temporal'] = ['temporal', 'trend']
            patterns['predictive'] = ['predictive', 'prediction']
        
        # General patterns
        patterns['performance'] = ['performance', 'ranking', 'comparison']
        patterns['metrics'] = ['mape', 'r2', 'correlation', 'heatmap']
        
        return patterns
    
    def _build_enhanced_content(self,
                               original: str,
                               diagrams: Dict[str, str],
                               plots: Dict[str, str],
                               report_type: str,
                               category: str) -> str:
        """Build enhanced report content"""
        enhanced = []
        
        # Add header with enhancement metadata
        enhanced.append("---")
        enhanced.append(f"**Enhanced Report** | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        enhanced.append(f"**Original Report Type:** {report_type} | **Category:** {category}")
        enhanced.append("---\n")
        
        # Add system architecture diagram at the beginning
        if 'architecture' in diagrams:
            enhanced.append("## System Architecture Overview")
            enhanced.append("")
            enhanced.append("The complete system architecture showing all layers from data sources to presentation:")
            enhanced.append("")
            enhanced.append("```mermaid")
            enhanced.append(diagrams['architecture'])
            enhanced.append("```")
            enhanced.append("")
        
        # Add data flow diagram
        if 'data_flow' in diagrams:
            enhanced.append("## Data Flow Architecture")
            enhanced.append("")
            enhanced.append("How data flows through the ML pipeline from sources to insights:")
            enhanced.append("")
            enhanced.append("```mermaid")
            enhanced.append(diagrams['data_flow'])
            enhanced.append("```")
            enhanced.append("")
        
        # Add process flowchart
        if 'process_flow' in diagrams:
            enhanced.append("## Process Workflow")
            enhanced.append("")
            enhanced.append("```mermaid")
            enhanced.append(diagrams['process_flow'])
            enhanced.append("```")
            enhanced.append("")
        
        # Add timeline if available
        if 'timeline' in diagrams:
            enhanced.append("## Phase Timeline")
            enhanced.append("")
            enhanced.append("```mermaid")
            enhanced.append(diagrams['timeline'])
            enhanced.append("```")
            enhanced.append("")
        
        # Add cluster visualization if available
        if 'clusters' in diagrams:
            enhanced.append("## Dataset Clusters and Relationships")
            enhanced.append("")
            enhanced.append("Datasets organized by performance, market segment, data source, and geography:")
            enhanced.append("")
            enhanced.append("```mermaid")
            enhanced.append(diagrams['clusters'])
            enhanced.append("```")
            enhanced.append("")
        
        # Add original content
        enhanced.append("---")
        enhanced.append("## Original Report Content")
        enhanced.append("")
        enhanced.append(original)
        enhanced.append("")
        
        # Add embedded plots section
        if plots:
            enhanced.append("---")
            enhanced.append("## Visualizations")
            enhanced.append("")
            
            for plot_name, plot_base64 in plots.items():
                enhanced.append(f"### {plot_name.replace('_', ' ').title()}")
                enhanced.append("")
                enhanced.append(f"![{plot_name}](data:image/png;base64,{plot_base64})")
                enhanced.append("")
        
        # Add business metrics section if available
        business_metrics = self._calculate_business_metrics_for_report(original, report_type)
        if business_metrics:
            enhanced.append("---")
            enhanced.append("## Business Impact & ROI")
            enhanced.append("")
            enhanced.append(self._format_business_metrics(business_metrics))
            enhanced.append("")
        
        return "\n".join(enhanced)
    
    def _build_storytelling_content(self,
                                   original: str,
                                   diagrams: Dict[str, str],
                                   plots: Dict[str, str],
                                   report_type: str,
                                   category: str) -> str:
        """Build storytelling version of the report"""
        return self.storyteller.transform_to_storytelling(
            original, diagrams, plots, report_type, category
        )
    
    def save_enhanced_report(self,
                            enhanced_content: str,
                            original_path: Path,
                            category: str) -> Path:
        """Save enhanced report to appropriate directory"""
        # Create category subdirectory
        category_dir = self.enhanced_dir / category
        category_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate filename
        original_name = original_path.stem
        enhanced_name = f"{original_name}_enhanced.md"
        output_path = category_dir / enhanced_name
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(enhanced_content)
        
        return output_path
    
    def save_storytelling_report(self,
                                storytelling_content: str,
                                original_path: Path,
                                category: str) -> Path:
        """Save storytelling report to appropriate directory"""
        # Create category subdirectory
        category_dir = self.storytelling_dir / category
        category_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate filename
        original_name = original_path.stem
        storytelling_name = f"{original_name}_storytelling.md"
        output_path = category_dir / storytelling_name
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(storytelling_content)
        
        return output_path
    
    def enhance_all_reports(self) -> Dict[str, Any]:
        """Enhance all reports in the system"""
        results = {
            'enhanced': [],
            'storytelling': [],
            'errors': []
        }
        
        # Define report mappings
        report_mappings = self._get_all_report_mappings()
        
        print(f"Found {len(report_mappings)} reports to enhance")
        
        for mapping in report_mappings:
            try:
                original_path = mapping['path']
                report_type = mapping['type']
                category = mapping['category']
                
                if not original_path.exists():
                    results['errors'].append(f"Report not found: {original_path}")
                    continue
                
                # Enhance report
                enhanced_content, storytelling_content = self.enhance_report(
                    original_path, report_type, category
                )
                
                # Save enhanced version
                enhanced_path = self.save_enhanced_report(
                    enhanced_content, original_path, category
                )
                results['enhanced'].append(str(enhanced_path))
                
                # Save storytelling version
                storytelling_path = self.save_storytelling_report(
                    storytelling_content, original_path, category
                )
                results['storytelling'].append(str(storytelling_path))
                
                print(f"[OK] Enhanced: {original_path.name}")
                
            except Exception as e:
                error_msg = f"Error enhancing {mapping.get('path', 'unknown')}: {str(e)}"
                results['errors'].append(error_msg)
                print(f"[ERROR] {error_msg}")
        
        return results
    
    def _get_all_report_mappings(self) -> List[Dict[str, Any]]:
        """Get mappings for all reports to enhance"""
        mappings = []
        base_dir = self.base_reports_dir
        
        # Phase-specific reports (check both phase_specific directory and base directory)
        phase_specific_dir = base_dir / 'phase_specific'
        if phase_specific_dir.exists():
            for phase_file in phase_specific_dir.glob('*.md'):
                if phase_file.is_file() and 'enhanced' not in phase_file.stem and 'storytelling' not in phase_file.stem:
                    phase_num = re.search(r'phase[_\s:]?(\d)', phase_file.stem.lower())
                    if phase_num:
                        mappings.append({
                            'path': phase_file,
                            'type': f"phase_{phase_num.group(1)}",
                            'category': 'phase_specific'
                        })
        
        # Also check base directory for phase reports (with colons in filename)
        for phase_file in base_dir.glob('phase_*.md'):
            if phase_file.is_file() and 'enhanced' not in phase_file.stem and 'storytelling' not in phase_file.stem and 'index' not in phase_file.stem.lower():
                phase_num = re.search(r'phase[_\s:]?(\d)', phase_file.stem.lower())
                if phase_num:
                    # Avoid duplicates
                    if not any(m['path'] == phase_file for m in mappings):
                        mappings.append({
                            'path': phase_file,
                            'type': f"phase_{phase_num.group(1)}",
                            'category': 'phase_specific'
                        })
        
        # Thematic reports (in base directory)
        thematic_reports = [
            ('arima_model_performance_analysis', 'arima', 'thematic'),
            ('inventory_optimization_analysis_report', 'inventory', 'thematic'),
            ('dataset_quality_assessment_report', 'quality', 'thematic'),
            ('comprehensive_technical_report', 'comprehensive', 'thematic'),
        ]
        
        for pattern, report_type, category in thematic_reports:
            for report_file in base_dir.glob(f'{pattern}*.md'):
                if report_file.is_file() and 'enhanced' not in report_file.stem and 'storytelling' not in report_file.stem:
                    mappings.append({
                        'path': report_file,
                        'type': report_type,
                        'category': category
                    })
        
        # Deep analysis reports
        deep_analysis_dir = base_dir / 'deep_analysis'
        if deep_analysis_dir.exists():
            for report_file in deep_analysis_dir.glob('*.md'):
                if report_file.is_file() and 'index' not in report_file.stem.lower() and 'enhanced' not in report_file.stem and 'storytelling' not in report_file.stem:
                    report_type = report_file.stem.lower().replace('_', ' ').replace('-', ' ')
                    # Extract phase number if present
                    phase_match = re.search(r'phase[_\s]?(\d)', report_type)
                    if phase_match:
                        report_type = f"phase_{phase_match.group(1)}"
                    mappings.append({
                        'path': report_file,
                        'type': report_type,
                        'category': 'deep_analysis'
                    })
        
        # Advanced analysis reports
        advanced_analysis_dir = base_dir / 'advanced_analysis'
        if advanced_analysis_dir.exists():
            for report_file in advanced_analysis_dir.glob('*.md'):
                if report_file.is_file() and 'index' not in report_file.stem.lower() and 'enhanced' not in report_file.stem and 'storytelling' not in report_file.stem:
                    report_type = report_file.stem.lower().replace('_', ' ').replace('-', ' ')
                    mappings.append({
                        'path': report_file,
                        'type': report_type,
                        'category': 'advanced_analysis'
                    })
        
        # Custom reports (in base directory)
        custom_reports = [
            ('technical_deep-dive_report', 'technical_deepdive', 'custom'),
            ('relatório_técnico_customizado', 'custom_technical', 'custom'),
        ]
        
        for pattern, report_type, category in custom_reports:
            for report_file in base_dir.glob(f'{pattern}*.md'):
                if report_file.is_file() and 'enhanced' not in report_file.stem and 'storytelling' not in report_file.stem:
                    mappings.append({
                        'path': report_file,
                        'type': report_type,
                        'category': category
                    })
        
        return mappings
    
    def _calculate_business_metrics_for_report(self, content: str, report_type: str) -> Optional[Dict[str, Any]]:
        """Calculate business metrics for a specific report"""
        if not self.business_metrics:
            return None
        try:
            # Extract MAPE from content
            import re
            mape_matches = re.findall(r'MAPE[:\s]+([\d.]+)%?', content, re.IGNORECASE)
            if mape_matches:
                # Get average MAPE
                mape_values = [float(m) for m in mape_matches if m.replace('.', '').isdigit()]
                if mape_values:
                    avg_mape = sum(mape_values) / len(mape_values)
                    baseline_mape = 25.0  # Industry baseline
                    mape_improvement = max(0, baseline_mape - avg_mape)
                    
                    if mape_improvement > 0:
                        inventory_savings = self.business_metrics.calculate_inventory_savings(mape_improvement)
                        stockout_reduction = self.business_metrics.calculate_stockout_reduction(mape_improvement)
                        operational_efficiency = self.business_metrics.calculate_operational_efficiency(mape_improvement)
                        
                        total_savings = (
                            inventory_savings["annual_savings"] +
                            stockout_reduction["annual_cost_reduction"] +
                            operational_efficiency["annual_savings"]
                        )
                        
                        roi = self.business_metrics.calculate_roi(total_savings)
                        
                        return {
                            "average_mape": avg_mape,
                            "mape_improvement": mape_improvement,
                            "inventory_savings": inventory_savings,
                            "stockout_reduction": stockout_reduction,
                            "operational_efficiency": operational_efficiency,
                            "total_annual_savings": total_savings,
                            "roi": roi
                        }
        except Exception as e:
            # Silently fail - business metrics are optional
            pass
        return None
    
    def _format_business_metrics(self, metrics: Dict[str, Any]) -> str:
        """Format business metrics as markdown"""
        formatted = []
        
        formatted.append("### Financial Impact Summary")
        formatted.append("")
        formatted.append(f"- **Average MAPE:** {metrics['average_mape']:.2f}%")
        formatted.append(f"- **MAPE Improvement:** {metrics['mape_improvement']:.2f}% (vs industry baseline)")
        formatted.append(f"- **Total Annual Savings:** ${metrics['total_annual_savings']:,.2f}")
        formatted.append("")
        
        formatted.append("### Savings Breakdown")
        formatted.append("")
        formatted.append(f"- **Inventory Cost Savings:** ${metrics['inventory_savings']['annual_savings']:,.2f}/year")
        formatted.append(f"- **Stockout Cost Reduction:** ${metrics['stockout_reduction']['annual_cost_reduction']:,.2f}/year")
        formatted.append(f"- **Operational Efficiency:** ${metrics['operational_efficiency']['annual_savings']:,.2f}/year")
        formatted.append("")
        
        if metrics.get('roi'):
            roi = metrics['roi']
            formatted.append("### Return on Investment (ROI)")
            formatted.append("")
            formatted.append(f"- **ROI:** {roi['roi_percent']:.2f}%")
            formatted.append(f"- **Payback Period:** {roi['payback_period_months']:.1f} months")
            formatted.append(f"- **Net Benefit:** ${roi['net_benefit']:,.2f}")
            formatted.append("")
        
        return "\n".join(formatted)

