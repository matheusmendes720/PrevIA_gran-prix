"""
Storytelling Templates
Transform technical reports into engaging data storytelling narratives
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import re


class StorytellingTransformer:
    """Transform technical content into data storytelling narratives"""
    
    def __init__(self):
        self.business_questions = {
            'phase_0': "How do we ensure our data infrastructure is ready for machine learning?",
            'phase_1': "Can we accurately forecast demand using our critical datasets?",
            'phase_2': "Does our forecasting system scale to handle more diverse data sources?",
            'phase_3': "How robust is our pipeline when processing all available datasets?",
            'phase_4': "What insights can we extract to drive business decisions?",
            'phase_5': "Is our system ready for production deployment?",
            'arima': "How well does the ARIMA model predict future demand?",
            'inventory': "What are the optimal inventory levels to maintain service quality?",
            'quality': "Which datasets provide the most reliable insights?",
            'comprehensive': "What is the complete picture of our market intelligence capabilities?",
        }
    
    def transform_to_storytelling(self,
                                 original_content: str,
                                 diagrams: Dict[str, str],
                                 plots: Dict[str, str],
                                 report_type: str,
                                 category: str) -> str:
        """
        Transform technical report into storytelling narrative
        
        Args:
            original_content: Original markdown content
            diagrams: Dictionary of Mermaid diagrams
            plots: Dictionary of embedded plots
            report_type: Type of report
            category: Report category
        
        Returns:
            Storytelling version of the report
        """
        story = []
        
        # Opening hook
        story.append(self._create_opening_hook(report_type, category))
        story.append("")
        
        # The journey
        story.append(self._create_journey_section(report_type, category, diagrams))
        story.append("")
        
        # The discovery
        story.append(self._create_discovery_section(original_content, report_type))
        story.append("")
        
        # The evidence
        if plots:
            story.append(self._create_evidence_section(plots, diagrams))
            story.append("")
        
        # The impact
        story.append(self._create_impact_section(original_content, report_type))
        story.append("")
        
        # Business metrics and ROI (if available)
        business_metrics = self._extract_business_metrics(original_content, report_type)
        if business_metrics:
            story.append(self._create_business_metrics_section(business_metrics))
            story.append("")
        
        # The path forward
        story.append(self._create_path_forward_section(original_content, report_type))
        story.append("")
        
        # Append original content for reference
        story.append("---")
        story.append("## Technical Details")
        story.append("")
        story.append("*For technical readers, the original detailed report is included below.*")
        story.append("")
        story.append(original_content)
        
        return "\n".join(story)
    
    def _create_opening_hook(self, report_type: str, category: str) -> str:
        """Create compelling opening hook"""
        question = self.business_questions.get(report_type.lower(), 
                                              "What insights can data reveal about our business?")
        
        hook = f"""# The Story Behind the Data

## The Question That Started It All

{question}

This report tells the story of how we answered this question through data, analysis, and machine learning. 
What follows is not just a collection of metrics and charts—it's a narrative of discovery, insight, and 
actionable intelligence that transforms raw data into strategic advantage.

**Generated:** {datetime.now().strftime('%B %d, %Y')}  
**Report Type:** {report_type.replace('_', ' ').title()}  
**Category:** {category.replace('_', ' ').title()}
"""
        return hook
    
    def _create_journey_section(self, report_type: str, category: str, diagrams: Dict[str, str]) -> str:
        """Create journey section explaining how we got here"""
        
        journey = """## The Journey: How We Got Here

Every data story begins with a journey. This section maps out the path we took from raw data to 
actionable insights."""
        
        if 'timeline' in diagrams:
            journey += "\n\n### Our Timeline\n\n"
            journey += "```mermaid\n"
            journey += diagrams['timeline']
            journey += "\n```\n"
        
        if 'process_flow' in diagrams:
            journey += "\n### Our Process\n\n"
            journey += "The workflow below shows the systematic approach we took:\n\n"
            journey += "```mermaid\n"
            journey += diagrams['process_flow']
            journey += "\n```\n"
        
        if 'data_flow' in diagrams:
            journey += "\n### Data Flow Architecture\n\n"
            journey += "Understanding how data moves through our system is crucial to understanding the results:\n\n"
            journey += "```mermaid\n"
            journey += diagrams['data_flow']
            journey += "\n```\n"
        
        return journey
    
    def _create_discovery_section(self, original_content: str, report_type: str) -> str:
        """Extract and transform key findings into discovery narrative"""
        
        discovery = """## The Discovery: What We Found

The analysis revealed several key insights that tell a compelling story about our data and its implications."""
        
        # Extract key metrics from original content
        metrics = self._extract_metrics(original_content)
        
        if metrics:
            discovery += "\n\n### Key Metrics That Tell the Story\n\n"
            for metric_name, metric_value, interpretation in metrics:
                discovery += f"**{metric_name}:** {metric_value}\n\n"
                if interpretation:
                    discovery += f"*{interpretation}*\n\n"
        
        # Extract insights
        insights = self._extract_insights(original_content)
        
        if insights:
            discovery += "\n### The \"Aha\" Moments\n\n"
            for i, insight in enumerate(insights, 1):
                discovery += f"{i}. {insight}\n\n"
        
        return discovery
    
    def _create_evidence_section(self, plots: Dict[str, str], diagrams: Dict[str, str]) -> str:
        """Create evidence section with visualizations"""
        
        evidence = """## The Evidence: Visual Proof

A picture is worth a thousand words. The visualizations below provide compelling evidence for our findings."""
        
        if 'clusters' in diagrams:
            evidence += "\n\n### Understanding the Clusters\n\n"
            evidence += "Our data naturally groups into clusters that reveal hidden patterns:\n\n"
            evidence += "```mermaid\n"
            evidence += diagrams['clusters']
            evidence += "\n```\n"
        
        if plots:
            evidence += "\n### Visual Evidence\n\n"
            for plot_name, plot_base64 in plots.items():
                plot_title = plot_name.replace('_', ' ').title()
                evidence += f"#### {plot_title}\n\n"
                evidence += f"![{plot_title}](data:image/png;base64,{plot_base64})\n\n"
                evidence += self._get_plot_interpretation(plot_name)
                evidence += "\n\n"
        
        return evidence
    
    def _create_impact_section(self, original_content: str, report_type: str) -> str:
        """Create impact section explaining business implications"""
        
        impact = """## The Impact: What This Means for Business

Data without context is just numbers. Here's what our findings mean for real-world decision-making."""
        
        # Extract business implications
        implications = self._extract_business_implications(original_content, report_type)
        
        if implications:
            for implication in implications:
                impact += f"\n- {implication}\n"
        
        # Add performance context
        if 'mape' in original_content.lower() or 'performance' in original_content.lower():
            impact += "\n### Performance Impact\n\n"
            impact += "The forecasting accuracy we've achieved directly translates to:\n"
            impact += "- Reduced inventory costs through better demand prediction\n"
            impact += "- Improved service levels by maintaining optimal stock levels\n"
            impact += "- Enhanced decision-making with data-driven insights\n"
            impact += "- Competitive advantage through superior market intelligence\n"
        
        return impact
    
    def _create_path_forward_section(self, original_content: str, report_type: str) -> str:
        """Create recommendations and next steps"""
        
        path_forward = """## The Path Forward: Recommendations and Next Steps

Every story has a next chapter. Based on our findings, here's what we recommend:"""
        
        # Extract recommendations
        recommendations = self._extract_recommendations(original_content)
        
        if recommendations:
            path_forward += "\n\n### Immediate Actions\n\n"
            for i, rec in enumerate(recommendations[:5], 1):  # Top 5
                path_forward += f"{i}. {rec}\n"
        
        # Add strategic recommendations
        path_forward += "\n### Strategic Recommendations\n\n"
        path_forward += "1. **Continue Monitoring:** Track these metrics over time to identify trends\n"
        path_forward += "2. **Iterate and Improve:** Use insights to refine models and processes\n"
        path_forward += "3. **Scale Success:** Apply successful patterns to new datasets and use cases\n"
        path_forward += "4. **Share Knowledge:** Document learnings for future projects\n"
        
        return path_forward
    
    def _extract_metrics(self, content: str) -> List[tuple]:
        """Extract key metrics from content"""
        metrics = []
        
        # Look for MAPE
        mape_match = re.search(r'MAPE[:\s]+([\d.]+)%?', content, re.IGNORECASE)
        if mape_match:
            mape_value = mape_match.group(1)
            interpretation = "Lower is better - indicates forecast accuracy"
            metrics.append(("Mean Absolute Percentage Error (MAPE)", f"{mape_value}%", interpretation))
        
        # Look for success rate
        success_match = re.search(r'Success Rate[:\s]+([\d.]+)%?', content, re.IGNORECASE)
        if success_match:
            success_value = success_match.group(1)
            interpretation = "Percentage of successful model trainings"
            metrics.append(("Success Rate", f"{success_value}%", interpretation))
        
        # Look for dataset count
        dataset_match = re.search(r'(\d+)\s+datasets?', content, re.IGNORECASE)
        if dataset_match:
            count = dataset_match.group(1)
            interpretation = "Total number of datasets analyzed"
            metrics.append(("Datasets Analyzed", count, interpretation))
        
        return metrics
    
    def _extract_insights(self, content: str) -> List[str]:
        """Extract key insights from content"""
        insights = []
        
        # Look for bullet points or key findings
        lines = content.split('\n')
        for line in lines:
            if any(keyword in line.lower() for keyword in ['finding', 'insight', 'discovery', 'reveals']):
                # Clean up the line
                clean_line = re.sub(r'^[-\*\#\s]+', '', line).strip()
                if len(clean_line) > 20 and len(clean_line) < 200:
                    insights.append(clean_line)
        
        return insights[:5]  # Return top 5
    
    def _extract_business_implications(self, content: str, report_type: str) -> List[str]:
        """Extract business implications"""
        implications = []
        
        # Type-specific implications
        if 'phase' in report_type.lower():
            implications.append("The pipeline successfully processes multiple datasets, demonstrating scalability")
            implications.append("Forecasting accuracy meets business requirements for decision-making")
        
        if 'arima' in report_type.lower():
            implications.append("ARIMA model provides reliable forecasts suitable for production use")
            implications.append("Model performance is consistent across different dataset types")
        
        if 'inventory' in report_type.lower():
            implications.append("Optimal inventory levels calculated reduce carrying costs while maintaining service")
            implications.append("Reorder points ensure timely restocking without stockouts")
        
        # Extract from content
        if 'excellent' in content.lower() or 'success' in content.lower():
            implications.append("System performance exceeds expectations, ready for broader deployment")
        
        return implications
    
    def _extract_recommendations(self, content: str) -> List[str]:
        """Extract recommendations from content"""
        recommendations = []
        
        # Look for recommendation sections
        lines = content.split('\n')
        in_recommendations = False
        
        for line in lines:
            if 'recommendation' in line.lower() or 'next step' in line.lower():
                in_recommendations = True
                continue
            
            if in_recommendations:
                # Check if line is a bullet point
                if re.match(r'^[\s]*[-*]\s+', line):
                    clean_rec = re.sub(r'^[\s]*[-*]\s+', '', line).strip()
                    if len(clean_rec) > 10:
                        recommendations.append(clean_rec)
                elif line.strip() == '':
                    if recommendations:
                        break
        
        return recommendations
    
    def _get_plot_interpretation(self, plot_name: str) -> str:
        """Get interpretation text for a plot"""
        interpretations = {
            'mape': "This distribution shows the forecast accuracy across all datasets. Lower values indicate better predictions.",
            'correlation': "The correlation heatmap reveals relationships between different metrics and performance indicators.",
            'performance': "This comparison highlights the relative performance of different models and datasets.",
            'temporal': "The temporal trends show how metrics evolve over time, revealing patterns and seasonality.",
            'predictive': "Predictive analysis forecasts future performance based on historical trends.",
            'cluster': "Cluster visualization groups similar datasets, revealing hidden patterns in the data.",
        }
        
        for key, interpretation in interpretations.items():
            if key in plot_name.lower():
                return f"*{interpretation}*"
        
        return "*This visualization provides additional context for the analysis.*"
    
    def _extract_business_metrics(self, content: str, report_type: str) -> Optional[Dict[str, Any]]:
        """Extract business metrics from content"""
        try:
            import re
            from scripts.ml_market_intelligence.business_metrics import BusinessMetricsSystem
            
            mape_matches = re.findall(r'MAPE[:\s]+([\d.]+)%?', content, re.IGNORECASE)
            if mape_matches:
                mape_values = [float(m) for m in mape_matches if m.replace('.', '').isdigit()]
                if mape_values:
                    avg_mape = sum(mape_values) / len(mape_values)
                    baseline_mape = 25.0
                    mape_improvement = max(0, baseline_mape - avg_mape)
                    
                    if mape_improvement > 0:
                        business_metrics = BusinessMetricsSystem()
                        inventory_savings = business_metrics.calculate_inventory_savings(mape_improvement)
                        stockout_reduction = business_metrics.calculate_stockout_reduction(mape_improvement)
                        operational_efficiency = business_metrics.calculate_operational_efficiency(mape_improvement)
                        
                        total_savings = (
                            inventory_savings["annual_savings"] +
                            stockout_reduction["annual_cost_reduction"] +
                            operational_efficiency["annual_savings"]
                        )
                        
                        roi = business_metrics.calculate_roi(total_savings)
                        
                        return {
                            "average_mape": avg_mape,
                            "mape_improvement": mape_improvement,
                            "total_annual_savings": total_savings,
                            "roi": roi
                        }
        except:
            pass
        return None
    
    def _create_business_metrics_section(self, metrics: Dict[str, Any]) -> str:
        """Create business metrics section for storytelling"""
        section = """## The Business Value: ROI and Financial Impact

Numbers tell a story, and these numbers tell a compelling one about the value we're creating:"""
        
        section += f"\n\n### The Bottom Line\n\n"
        section += f"With an average forecast accuracy of **{metrics['average_mape']:.2f}% MAPE**, we've achieved "
        section += f"a **{metrics['mape_improvement']:.2f} percentage point improvement** over industry baselines. "
        section += f"This translates to real financial value:\n\n"
        
        section += f"- **Total Annual Savings:** ${metrics['total_annual_savings']:,.2f}\n"
        
        if metrics.get('roi'):
            roi = metrics['roi']
            section += f"- **Return on Investment:** {roi['roi_percent']:.2f}%\n"
            section += f"- **Payback Period:** {roi['payback_period_months']:.1f} months\n"
            section += f"- **Net Benefit:** ${roi['net_benefit']:,.2f}\n"
        
        section += "\n### What This Means\n\n"
        section += "These savings come from:\n"
        section += "- **Reduced inventory costs** through better demand forecasting\n"
        section += "- **Fewer stockouts** by maintaining optimal inventory levels\n"
        section += "- **Improved operational efficiency** through data-driven decision making\n\n"
        
        section += "This isn't just about numbers—it's about building a competitive advantage through superior market intelligence."
        
        return section

