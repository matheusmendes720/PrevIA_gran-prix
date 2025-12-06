"""
Advanced Reporting System
Generate comprehensive reports with charts, graphs, and analytics
"""

import logging
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
import json

logger = logging.getLogger(__name__)

# Optional visualization imports
try:
    import matplotlib.pyplot as plt
    import seaborn as sns
    from matplotlib.backends.backend_pdf import PdfPages
    VIZ_AVAILABLE = True
except ImportError:
    VIZ_AVAILABLE = False
    logger.warning("matplotlib/seaborn not available - chart generation will be limited")


class AdvancedReporter:
    """Advanced reporting with charts and analytics"""
    
    def __init__(self, towers_df: pd.DataFrame, output_dir: Path):
        self.df = towers_df.copy()
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_comprehensive_report(self, report_name: str = "comprehensive_report") -> Path:
        """Generate comprehensive PDF report with charts"""
        if not VIZ_AVAILABLE:
            logger.warning("Visualization libraries not available - generating text report")
            return self._generate_text_report(report_name)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        pdf_path = self.output_dir / f"{report_name}_{timestamp}.pdf"
        
        logger.info("Generating comprehensive PDF report...")
        
        with PdfPages(pdf_path) as pdf:
            # Page 1: Executive Summary
            self._add_executive_summary_page(pdf)
            
            # Page 2: Overview Statistics
            self._add_statistics_page(pdf)
            
            # Page 3: Regional Analysis
            if 'region' in self.df.columns:
                self._add_regional_analysis_page(pdf)
            
            # Page 4: State Analysis
            if 'state_code' in self.df.columns:
                self._add_state_analysis_page(pdf)
            
            # Page 5: Status Distribution
            if 'status' in self.df.columns:
                self._add_status_analysis_page(pdf)
            
            # Page 6: Coverage Analysis
            if 'coverage_score' in self.df.columns:
                self._add_coverage_analysis_page(pdf)
            
            # Page 7: Quality Metrics
            self._add_quality_metrics_page(pdf)
            
            # Page 8: Recommendations
            self._add_recommendations_page(pdf)
        
        logger.info(f"✓ Comprehensive report saved: {pdf_path}")
        return pdf_path
    
    def _add_executive_summary_page(self, pdf):
        """Add executive summary page"""
        fig, ax = plt.subplots(figsize=(11, 8.5))
        ax.axis('off')
        
        summary_text = f"""
        TOWER LOCATION SYSTEM - EXECUTIVE SUMMARY
        
        Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        
        OVERVIEW
        --------
        Total Towers: {len(self.df):,}
        Regions: {self.df['region'].nunique() if 'region' in self.df.columns else 'N/A'}
        States: {self.df['state_code'].nunique() if 'state_code' in self.df.columns else 'N/A'}
        Maintenance Zones: {self.df['maintenance_zone'].nunique() if 'maintenance_zone' in self.df.columns else 'N/A'}
        
        KEY METRICS
        -----------
        Average Coverage Score: {self.df['coverage_score'].mean():.1f}% if 'coverage_score' in self.df.columns else 'N/A'}
        Total Active Towers: {len(self.df[self.df['status'] == 'active']) if 'status' in self.df.columns else 'N/A'}
        Quality Score: {self.df.get('quality_score', pd.Series([0])).mean():.1f} if 'quality_score' in self.df.columns else 'N/A'}
        
        RECOMMENDATIONS
        ---------------
        1. Continue monitoring coverage gaps
        2. Optimize maintenance routes
        3. Enhance data quality where needed
        4. Expand coverage in priority areas
        """
        
        ax.text(0.1, 0.9, summary_text, transform=ax.transAxes,
                fontsize=12, verticalalignment='top', family='monospace')
        
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _add_statistics_page(self, pdf):
        """Add statistics page with charts"""
        fig, axes = plt.subplots(2, 2, figsize=(11, 8.5))
        fig.suptitle('System Statistics Overview', fontsize=16, fontweight='bold')
        
        # Chart 1: Total towers over time (if available)
        axes[0, 0].text(0.5, 0.5, f'Total Towers: {len(self.df):,}', 
                       ha='center', va='center', fontsize=20, fontweight='bold')
        axes[0, 0].set_title('Total Towers')
        axes[0, 0].axis('off')
        
        # Chart 2: Regional distribution
        if 'region' in self.df.columns:
            region_counts = self.df['region'].value_counts()
            axes[0, 1].bar(range(len(region_counts)), region_counts.values)
            axes[0, 1].set_xticks(range(len(region_counts)))
            axes[0, 1].set_xticklabels(region_counts.index, rotation=45, ha='right')
            axes[0, 1].set_title('Towers by Region')
            axes[0, 1].set_ylabel('Count')
        
        # Chart 3: Status distribution
        if 'status' in self.df.columns:
            status_counts = self.df['status'].value_counts()
            axes[1, 0].pie(status_counts.values, labels=status_counts.index, autopct='%1.1f%%')
            axes[1, 0].set_title('Status Distribution')
        
        # Chart 4: Coverage distribution
        if 'coverage_score' in self.df.columns:
            axes[1, 1].hist(self.df['coverage_score'], bins=20, edgecolor='black')
            axes[1, 1].set_title('Coverage Score Distribution')
            axes[1, 1].set_xlabel('Coverage Score')
            axes[1, 1].set_ylabel('Frequency')
        
        plt.tight_layout()
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _add_regional_analysis_page(self, pdf):
        """Add regional analysis page"""
        fig, ax = plt.subplots(figsize=(11, 8.5))
        
        region_stats = self.df.groupby('region').agg({
            'tower_id': 'count',
            'coverage_score': 'mean' if 'coverage_score' in self.df.columns else 'count',
        }).round(2)
        
        region_stats.plot(kind='bar', ax=ax)
        ax.set_title('Regional Analysis', fontsize=14, fontweight='bold')
        ax.set_xlabel('Region')
        ax.set_ylabel('Count / Average Score')
        ax.legend(['Tower Count', 'Avg Coverage Score'])
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _add_state_analysis_page(self, pdf):
        """Add state analysis page"""
        fig, ax = plt.subplots(figsize=(11, 8.5))
        
        state_counts = self.df['state_code'].value_counts().head(15)
        state_counts.plot(kind='barh', ax=ax, color='steelblue')
        ax.set_title('Top 15 States by Tower Count', fontsize=14, fontweight='bold')
        ax.set_xlabel('Number of Towers')
        plt.tight_layout()
        
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _add_status_analysis_page(self, pdf):
        """Add status analysis page"""
        fig, ax = plt.subplots(figsize=(11, 8.5))
        
        status_counts = self.df['status'].value_counts()
        status_counts.plot(kind='pie', ax=ax, autopct='%1.1f%%', startangle=90)
        ax.set_title('Tower Status Distribution', fontsize=14, fontweight='bold')
        ax.set_ylabel('')
        plt.tight_layout()
        
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _add_coverage_analysis_page(self, pdf):
        """Add coverage analysis page"""
        if 'coverage_score' not in self.df.columns:
            return
        
        fig, axes = plt.subplots(1, 2, figsize=(11, 8.5))
        
        # Coverage distribution
        axes[0].hist(self.df['coverage_score'], bins=30, edgecolor='black', color='skyblue')
        axes[0].set_title('Coverage Score Distribution')
        axes[0].set_xlabel('Coverage Score')
        axes[0].set_ylabel('Frequency')
        axes[0].axvline(self.df['coverage_score'].mean(), color='red', 
                       linestyle='--', label=f'Mean: {self.df["coverage_score"].mean():.1f}')
        axes[0].legend()
        
        # Coverage by region
        if 'region' in self.df.columns:
            coverage_by_region = self.df.groupby('region')['coverage_score'].mean()
            coverage_by_region.plot(kind='bar', ax=axes[1], color='coral')
            axes[1].set_title('Average Coverage by Region')
            axes[1].set_xlabel('Region')
            axes[1].set_ylabel('Average Coverage Score')
            axes[1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _add_quality_metrics_page(self, pdf):
        """Add quality metrics page"""
        fig, ax = plt.subplots(figsize=(11, 8.5))
        ax.axis('off')
        
        quality_text = f"""
        DATA QUALITY METRICS
        
        Completeness: {self._calculate_completeness():.1f}%
        Duplicate Rate: {self._calculate_duplicate_rate():.2f}%
        Coordinate Validity: {self._calculate_coordinate_validity():.1f}%
        
        RECOMMENDATIONS
        ---------------
        • Maintain data quality standards
        • Regular validation checks
        • Automated quality monitoring
        """
        
        ax.text(0.1, 0.5, quality_text, transform=ax.transAxes,
                fontsize=14, verticalalignment='center', family='monospace')
        
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _add_recommendations_page(self, pdf):
        """Add recommendations page"""
        fig, ax = plt.subplots(figsize=(11, 8.5))
        ax.axis('off')
        
        recommendations = """
        STRATEGIC RECOMMENDATIONS
        
        1. COVERAGE EXPANSION
           • Identify and prioritize coverage gaps
           • Optimize tower placement
           • Expand in high-demand areas
        
        2. MAINTENANCE OPTIMIZATION
           • Optimize maintenance routes
           • Prioritize high-priority towers
           • Implement predictive maintenance
        
        3. DATA QUALITY
           • Regular data validation
           • Automated quality checks
           • Continuous monitoring
        
        4. PERFORMANCE IMPROVEMENT
           • Monitor system performance
           • Optimize processing pipelines
           • Scale as needed
        """
        
        ax.text(0.1, 0.5, recommendations, transform=ax.transAxes,
                fontsize=12, verticalalignment='center', family='monospace')
        
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _generate_text_report(self, report_name: str) -> Path:
        """Generate text-based report fallback"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        txt_path = self.output_dir / f"{report_name}_{timestamp}.txt"
        
        with open(txt_path, 'w') as f:
            f.write(f"TOWER LOCATION SYSTEM REPORT\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"Total Towers: {len(self.df):,}\n")
            f.write(f"Regions: {self.df['region'].nunique() if 'region' in self.df.columns else 'N/A'}\n")
            f.write(f"States: {self.df['state_code'].nunique() if 'state_code' in self.df.columns else 'N/A'}\n")
        
        logger.info(f"✓ Text report saved: {txt_path}")
        return txt_path
    
    def _calculate_completeness(self) -> float:
        """Calculate data completeness percentage"""
        total_cells = len(self.df) * len(self.df.columns)
        missing_cells = self.df.isna().sum().sum()
        return (1 - missing_cells / total_cells) * 100 if total_cells > 0 else 100
    
    def _calculate_duplicate_rate(self) -> float:
        """Calculate duplicate rate"""
        if 'tower_id' in self.df.columns:
            duplicates = self.df.duplicated(subset=['tower_id']).sum()
            return (duplicates / len(self.df)) * 100 if len(self.df) > 0 else 0
        return 0
    
    def _calculate_coordinate_validity(self) -> float:
        """Calculate coordinate validity percentage"""
        if 'latitude' in self.df.columns and 'longitude' in self.df.columns:
            valid = self.df[
                self.df['latitude'].notna() & 
                self.df['longitude'].notna()
            ]
            return (len(valid) / len(self.df)) * 100 if len(self.df) > 0 else 0
        return 0

