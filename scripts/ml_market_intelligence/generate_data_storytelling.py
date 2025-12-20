"""
Data Storytelling Report Generator
Transforms technical reports into engaging data stories with integrated visualizations
Organized by dataset clusters
"""
import os
import sys
from pathlib import Path
import json
from datetime import datetime
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
import matplotlib.pyplot as plt
import seaborn as sns
from PIL import Image
import base64
from io import BytesIO

# Add project root to path
project_root = Path(__file__).parent.parent.parent
os.chdir(project_root)
sys.path.insert(0, str(project_root))

# Configure plotting
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")


class DataStorytellingGenerator:
    """Generate data storytelling reports with integrated visualizations"""
    
    def __init__(self):
        self.project_root = project_root
        self.output_dir = project_root / 'data' / 'ml_market_intelligence' / 'data_storytelling'
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.viz_dir = self.output_dir / 'visualizations'
        self.viz_dir.mkdir(parents=True, exist_ok=True)
        
        # Load all phase results
        self.phase_data = self._load_all_phase_data()
        self.all_datasets_df = self._build_comprehensive_dataframe()
        self.dataset_clusters = self._categorize_datasets()
        
        # Load existing visualizations
        self.existing_viz = self._load_existing_visualizations()
    
    def _load_all_phase_data(self) -> Dict[str, Any]:
        """Load results from all phases"""
        data = {}
        
        for phase_num in [1, 2, 3]:
            phase_key = f'phase_{phase_num}'
            phase_file = None
            
            if phase_num == 1:
                phase_file = project_root / 'data' / 'ml_market_intelligence' / 'phase_1_mvp' / 'reports' / 'phase_1_mvp_enhanced_results.json'
            elif phase_num == 2:
                phase_file = project_root / 'data' / 'ml_market_intelligence' / 'phase_2_expansion' / 'reports' / 'phase_2_expansion_results.json'
            elif phase_num == 3:
                phase_file = project_root / 'data' / 'ml_market_intelligence' / 'phase_3_complete' / 'reports' / 'phase_3_complete_results.json'
            
            if phase_file and phase_file.exists():
                try:
                    with open(phase_file, 'r', encoding='utf-8') as f:
                        data[phase_key] = json.load(f)
                except Exception as e:
                    print(f"Warning: Could not load {phase_key}: {e}")
        
        return data
    
    def _build_comprehensive_dataframe(self) -> pd.DataFrame:
        """Build comprehensive DataFrame with all datasets"""
        rows = []
        
        for phase_key in ['phase_1', 'phase_2', 'phase_3']:
            phase_data = self.phase_data.get(phase_key, {})
            datasets = phase_data.get('datasets', {})
            
            for name, data in datasets.items():
                if data.get('status') == 'SUCCESS':
                    arima_metrics = data.get('arima_metrics', {})
                    if isinstance(arima_metrics, dict):
                        mape = arima_metrics.get('mape', np.nan)
                        mae = arima_metrics.get('mae', np.nan)
                        rmse = arima_metrics.get('rmse', np.nan)
                        r2 = arima_metrics.get('r2', np.nan)
                    else:
                        mape = mae = rmse = r2 = np.nan
                    
                    rp = data.get('reorder_point', np.nan)
                    if isinstance(rp, dict):
                        rp = rp.get('reorder_point', np.nan)
                    
                    rows.append({
                        'dataset': name,
                        'phase': phase_key.replace('phase_', 'Phase ').replace('_', ' ').title(),
                        'mape': float(mape) if not pd.isna(mape) else np.nan,
                        'mae': float(mae) if not pd.isna(mae) else np.nan,
                        'rmse': float(rmse) if not pd.isna(rmse) else np.nan,
                        'r2': float(r2) if not pd.isna(r2) else np.nan,
                        'reorder_point': float(rp) if not pd.isna(rp) else np.nan,
                        'rows_total': int(data.get('rows_total', 0)) if isinstance(data.get('rows_total'), (int, float)) else np.nan,
                    })
        
        return pd.DataFrame(rows)
    
    def _categorize_datasets(self) -> Dict[str, List[str]]:
        """Categorize datasets by market cluster"""
        categories = {
            'Telecom': [],
            'E-commerce': [],
            'Supply Chain': [],
            'IoT': [],
            'Network': [],
            'Other': []
        }
        
        for dataset in self.all_datasets_df['dataset'].unique():
            dataset_lower = dataset.lower()
            if any(term in dataset_lower for term in ['telecom', 'broadband', 'mobile', 'operator', 'milan']):
                categories['Telecom'].append(dataset)
            elif any(term in dataset_lower for term in ['ecommerce', 'e-commerce', 'olist', 'retail']):
                categories['E-commerce'].append(dataset)
            elif any(term in dataset_lower for term in ['supply', 'chain', 'logistics', 'warehouse']):
                categories['Supply Chain'].append(dataset)
            elif 'iot' in dataset_lower:
                categories['IoT'].append(dataset)
            elif any(term in dataset_lower for term in ['network', 'fault']):
                categories['Network'].append(dataset)
            else:
                categories['Other'].append(dataset)
        
        return {k: v for k, v in categories.items() if v}
    
    def _load_existing_visualizations(self) -> Dict[str, Path]:
        """Load paths to existing visualizations"""
        viz_paths = {}
        
        # Deep analysis visualizations
        deep_viz_dir = project_root / 'data' / 'ml_market_intelligence' / 'custom_reports' / 'deep_analysis' / 'visualizations'
        if deep_viz_dir.exists():
            for viz_file in deep_viz_dir.glob('*.png'):
                viz_paths[viz_file.stem] = viz_file
        
        # Advanced analysis visualizations
        adv_viz_dir = project_root / 'data' / 'ml_market_intelligence' / 'custom_reports' / 'advanced_analysis' / 'visualizations'
        if adv_viz_dir.exists():
            for viz_file in adv_viz_dir.glob('*.png'):
                viz_paths[viz_file.stem] = viz_file
        
        return viz_paths
    
    def _create_cluster_story_visualization(self, cluster_name: str, cluster_datasets: List[str]) -> Optional[Path]:
        """Create visualization for a cluster story"""
        cluster_df = self.all_datasets_df[self.all_datasets_df['dataset'].isin(cluster_datasets)]
        
        if cluster_df.empty or 'mape' not in cluster_df.columns:
            return None
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle(f'{cluster_name} Cluster - Performance Story', fontsize=16, fontweight='bold')
        
        # MAPE distribution
        mape_values = cluster_df['mape'].dropna()
        if len(mape_values) > 0:
            axes[0, 0].hist(mape_values, bins=min(10, len(mape_values)), edgecolor='black', alpha=0.7, color='steelblue')
            axes[0, 0].axvline(mape_values.mean(), color='r', linestyle='--', linewidth=2, label=f'Mean: {mape_values.mean():.1f}%')
            axes[0, 0].set_xlabel('MAPE (%)')
            axes[0, 0].set_ylabel('Frequency')
            axes[0, 0].set_title(f'{cluster_name} - Forecast Accuracy Distribution')
            axes[0, 0].legend()
            axes[0, 0].grid(True, alpha=0.3)
        
        # Performance ranking
        if len(mape_values) > 0:
            ranked = cluster_df.nsmallest(min(10, len(cluster_df)), 'mape')[['dataset', 'mape']]
            axes[0, 1].barh(range(len(ranked)), ranked['mape'].values, color='coral')
            axes[0, 1].set_yticks(range(len(ranked)))
            axes[0, 1].set_yticklabels([d[:30] + '...' if len(d) > 30 else d for d in ranked['dataset']], fontsize=8)
            axes[0, 1].set_xlabel('MAPE (%)')
            axes[0, 1].set_title(f'{cluster_name} - Top Performers')
            axes[0, 1].grid(True, alpha=0.3, axis='x')
        
        # R² distribution
        r2_values = cluster_df['r2'].dropna()
        if len(r2_values) > 0:
            axes[1, 0].hist(r2_values, bins=min(10, len(r2_values)), edgecolor='black', alpha=0.7, color='green')
            axes[1, 0].axvline(r2_values.mean(), color='r', linestyle='--', linewidth=2, label=f'Mean: {r2_values.mean():.2f}')
            axes[1, 0].set_xlabel('R² Score')
            axes[1, 0].set_ylabel('Frequency')
            axes[1, 0].set_title(f'{cluster_name} - Model Fit Quality')
            axes[1, 0].legend()
            axes[1, 0].grid(True, alpha=0.3)
        
        # Reorder points
        rp_values = cluster_df['reorder_point'].dropna()
        if len(rp_values) > 0:
            axes[1, 1].boxplot(rp_values, vert=True)
            axes[1, 1].set_ylabel('Reorder Point (units)')
            axes[1, 1].set_title(f'{cluster_name} - Inventory Management')
            axes[1, 1].grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        filename = f'{cluster_name.lower().replace(" ", "_")}_story.png'
        filepath = self.viz_dir / filename
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        return filepath
    
    def _generate_storytelling_narrative(self, cluster_name: str, cluster_datasets: List[str]) -> str:
        """Generate storytelling narrative for a cluster"""
        cluster_df = self.all_datasets_df[self.all_datasets_df['dataset'].isin(cluster_datasets)]
        
        if cluster_df.empty:
            return f"## The {cluster_name} Story\n\n*Data collection in progress...*\n"
        
        # Calculate metrics
        avg_mape = cluster_df['mape'].mean() if 'mape' in cluster_df.columns else np.nan
        avg_r2 = cluster_df['r2'].mean() if 'r2' in cluster_df.columns else np.nan
        total_datasets = len(cluster_df)
        high_performers = len(cluster_df[cluster_df['mape'] < 15]) if 'mape' in cluster_df.columns else 0
        
        # Performance adjectives
        if not pd.isna(avg_mape):
            if avg_mape < 10:
                perf_desc = "exceptional"
                perf_emoji = "🌟"
            elif avg_mape < 15:
                perf_desc = "excellent"
                perf_emoji = "✨"
            elif avg_mape < 25:
                perf_desc = "good"
                perf_emoji = "👍"
            elif avg_mape < 35:
                perf_desc = "moderate"
                perf_emoji = "📊"
            else:
                perf_desc = "challenging"
                perf_emoji = "🔧"
        else:
            perf_desc = "under analysis"
            perf_emoji = "📈"
        
        narrative = f"""## The {cluster_name} Story {perf_emoji}

### Chapter 1: The Journey Begins

In the vast landscape of market intelligence, the **{cluster_name}** cluster emerges as a fascinating chapter in our data-driven narrative. With **{total_datasets} datasets** under our analytical lens, we embark on a journey to uncover the hidden patterns and predictive insights that shape this market segment.

### Chapter 2: The Performance Tale

Our forecasting models have been hard at work, analyzing historical patterns and predicting future trends. The results tell a compelling story:

- **Average Forecast Accuracy:** {avg_mape:.2f}% MAPE ({perf_desc} performance) {perf_emoji if not pd.isna(avg_mape) else ""}
- **Model Quality:** {avg_r2:.3f} R² score
- **High Performers:** {high_performers} out of {total_datasets} datasets achieving MAPE < 15%

The {cluster_name} cluster demonstrates {perf_desc} forecasting capabilities, with {'most' if high_performers > total_datasets/2 else 'some' if high_performers > 0 else 'opportunities for improvement in'} datasets showing exceptional accuracy.

### Chapter 3: The Heroes of the Story

Let's meet the standout performers in this cluster:

"""
        
        # Top performers
        if 'mape' in cluster_df.columns:
            top_performers = cluster_df.nsmallest(min(3, len(cluster_df)), 'mape')
            for idx, (_, row) in enumerate(top_performers.iterrows(), 1):
                dataset_name = row['dataset'].replace('_', ' ').title()
                mape_val = row['mape']
                narrative += f"**{idx}. {dataset_name}** 🏆\n"
                narrative += f"   - Forecast Accuracy: {mape_val:.2f}% MAPE\n"
                narrative += f"   - Status: {'🌟 Exceptional' if mape_val < 10 else '✨ Excellent' if mape_val < 15 else '👍 Good'}\n\n"
        
        narrative += f"""### Chapter 4: The Market Landscape

The {cluster_name} market represents a {'significant' if total_datasets >= 5 else 'growing' if total_datasets >= 3 else 'niche'} segment in our comprehensive analysis. With {total_datasets} datasets analyzed, we've gained deep insights into:

- Market dynamics and trends
- Demand forecasting patterns
- Inventory optimization opportunities
- Competitive positioning

### Chapter 5: The Path Forward

Based on our analysis, the {cluster_name} cluster {'shows strong potential' if not pd.isna(avg_mape) and avg_mape < 20 else 'presents opportunities for optimization' if not pd.isna(avg_mape) else 'requires further investigation'}. 

**Key Recommendations:**
- {'Continue leveraging high-performing models' if high_performers > 0 else 'Focus on model optimization'}
- {'Expand successful forecasting approaches to other datasets' if high_performers > 0 else 'Investigate data quality and feature engineering'}
- Monitor market trends and adapt forecasts accordingly

### The Story Continues...

As we continue to refine our models and expand our dataset coverage, the {cluster_name} story evolves. Each new insight brings us closer to understanding the complex dynamics of this market segment.

*"In data, we find patterns. In patterns, we find stories. In stories, we find intelligence."*

---
"""
        
        return narrative
    
    def generate_cluster_story(self, cluster_name: str, cluster_datasets: List[str]) -> str:
        """Generate complete data storytelling report for a cluster"""
        print(f"\n📖 Generating story for {cluster_name} cluster...")
        
        # Create cluster visualization
        cluster_viz = self._create_cluster_story_visualization(cluster_name, cluster_datasets)
        
        # Generate narrative
        narrative = self._generate_storytelling_narrative(cluster_name, cluster_datasets)
        
        # Get cluster metrics
        cluster_df = self.all_datasets_df[self.all_datasets_df['dataset'].isin(cluster_datasets)]
        
        # Build complete story report
        story_content = f"""# {cluster_name} Market Intelligence - A Data Story

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Cluster:** {cluster_name}  
**Datasets Analyzed:** {len(cluster_datasets)}

---

{narrative}

## Visual Storytelling

"""
        
        # Add cluster visualization
        if cluster_viz:
            rel_path = cluster_viz.relative_to(self.project_root)
            story_content += f"![{cluster_name} Cluster Performance Story]({rel_path})\n\n"
            story_content += f"*This visualization tells the complete performance story of the {cluster_name} cluster, showing forecast accuracy, model quality, and inventory management insights.*\n\n"
        
        # Add existing relevant visualizations
        story_content += "## Supporting Visualizations\n\n"
        
        # Find relevant existing visualizations
        relevant_viz = []
        for viz_name, viz_path in self.existing_viz.items():
            if any(term in viz_name.lower() for term in ['phase', 'cross', 'temporal', 'predictive']):
                relevant_viz.append((viz_name, viz_path))
        
        for viz_name, viz_path in relevant_viz[:3]:  # Limit to 3 most relevant
            rel_path = viz_path.relative_to(self.project_root)
            story_content += f"![{viz_name.replace('_', ' ').title()}]({rel_path})\n\n"
        
        # Add detailed metrics table
        if not cluster_df.empty:
            story_content += "## Detailed Metrics\n\n"
            story_content += "| Dataset | MAPE (%) | R² | Reorder Point | Status |\n"
            story_content += "| --- | --- | --- | --- | --- |\n"
            
            for _, row in cluster_df.iterrows():
                dataset = row['dataset'].replace('_', ' ').title()
                mape = f"{row['mape']:.2f}" if not pd.isna(row['mape']) else "N/A"
                r2 = f"{row['r2']:.3f}" if not pd.isna(row['r2']) else "N/A"
                rp = f"{row['reorder_point']:.0f}" if not pd.isna(row['reorder_point']) else "N/A"
                
                if not pd.isna(row['mape']):
                    if row['mape'] < 15:
                        status = "🌟 Excellent"
                    elif row['mape'] < 25:
                        status = "👍 Good"
                    else:
                        status = "📊 Needs Improvement"
                else:
                    status = "📈 In Analysis"
                
                story_content += f"| {dataset} | {mape} | {r2} | {rp} | {status} |\n"
        
        story_content += "\n---\n\n"
        story_content += "*This data story is part of the ML Market Intelligence comprehensive analysis.*\n"
        story_content += f"*For more insights, explore other cluster stories and the complete technical reports.*\n"
        
        # Save story
        safe_name = cluster_name.lower().replace(' ', '_').replace('-', '_')
        story_file = self.output_dir / f"{safe_name}_data_story_{datetime.now().strftime('%Y%m%d')}.md"
        
        with open(story_file, 'w', encoding='utf-8') as f:
            f.write(story_content)
        
        print(f"✅ Story saved: {story_file}")
        return str(story_file)
    
    def generate_master_storytelling_report(self):
        """Generate master storytelling report that ties all clusters together"""
        print("\n📚 Generating master storytelling report...")
        
        master_content = f"""# ML Market Intelligence - The Complete Data Story

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Total Datasets Analyzed:** {len(self.all_datasets_df)}  
**Market Clusters:** {len(self.dataset_clusters)}

---

## Prologue: The Quest for Market Intelligence

In an era where data drives decisions, we embarked on an ambitious journey: to transform raw market data into actionable intelligence. Through the power of machine learning and advanced analytics, we've uncovered stories hidden within numbers, patterns within chaos, and insights within complexity.

This is the story of how we analyzed **{len(self.all_datasets_df)} datasets** across **{len(self.dataset_clusters)} market clusters**, building a comprehensive understanding of market dynamics, forecasting future trends, and optimizing business decisions.

---

## Part I: The Landscape

### The Market Clusters

Our analysis spans multiple market segments, each with its own unique characteristics and challenges:

"""
        
        # Add cluster summaries
        for cluster_name, cluster_datasets in self.dataset_clusters.items():
            cluster_df = self.all_datasets_df[self.all_datasets_df['dataset'].isin(cluster_datasets)]
            avg_mape = cluster_df['mape'].mean() if 'mape' in cluster_df.columns and not cluster_df.empty else np.nan
            
            master_content += f"#### {cluster_name} Cluster\n\n"
            master_content += f"- **Datasets:** {len(cluster_datasets)}\n"
            if not pd.isna(avg_mape):
                master_content += f"- **Average Forecast Accuracy:** {avg_mape:.2f}% MAPE\n"
            master_content += f"- **Story:** See [{cluster_name} Data Story]({cluster_name.lower().replace(' ', '_')}_data_story_{datetime.now().strftime('%Y%m%d')}.md)\n\n"
        
        master_content += """---

## Part II: The Journey

### Phase 0: Foundation
*Setting the stage for our data-driven adventure*

### Phase 1: MVP - The First Steps
*Proving the concept with critical datasets*

### Phase 2: Expansion - Growing the Story
*Scaling our analysis to high-priority markets*

### Phase 3: Completion - The Full Picture
*Comprehensive analysis across all available data*

### Phase 4: Intelligence - The Insights
*Transforming data into actionable intelligence*

### Phase 5: Optimization - The Refinement
*Perfecting our models and processes*

---

## Part III: The Insights

### Key Discoveries

"""
        
        # Overall statistics
        overall_mape = self.all_datasets_df['mape'].mean() if 'mape' in self.all_datasets_df.columns else np.nan
        high_performers = len(self.all_datasets_df[self.all_datasets_df['mape'] < 15]) if 'mape' in self.all_datasets_df.columns else 0
        
        master_content += f"""
- **Overall Forecast Accuracy:** {overall_mape:.2f}% MAPE (if available)
- **High Performers:** {high_performers} datasets achieving MAPE < 15%
- **Market Coverage:** {len(self.dataset_clusters)} distinct market segments
- **Total Forecasts Generated:** {len(self.all_datasets_df)}

### The Heroes

Our top-performing datasets demonstrate exceptional forecasting capabilities:

"""
        
        # Top 5 performers
        if 'mape' in self.all_datasets_df.columns:
            top_5 = self.all_datasets_df.nsmallest(5, 'mape')
            for idx, (_, row) in enumerate(top_5.iterrows(), 1):
                dataset = row['dataset'].replace('_', ' ').title()
                mape = row['mape']
                master_content += f"{idx}. **{dataset}** - {mape:.2f}% MAPE 🏆\n"
        
        master_content += """

---

## Part IV: The Stories by Cluster

Each market cluster has its own unique narrative. Explore the detailed stories:

"""
        
        for cluster_name in self.dataset_clusters.keys():
            safe_name = cluster_name.lower().replace(' ', '_').replace('-', '_')
            master_content += f"- [{cluster_name} Data Story]({safe_name}_data_story_{datetime.now().strftime('%Y%m%d')}.md)\n"
        
        master_content += f"""

---

## Epilogue: The Future

As we continue to collect data, refine models, and expand our analysis, the story of market intelligence evolves. Each new dataset adds a chapter, each new insight deepens our understanding, and each new forecast guides better decisions.

*"The best stories are those that help us see the future more clearly."*

---

**Explore the Stories:**
- Individual cluster stories provide detailed narratives for each market segment
- Technical reports offer comprehensive statistical analysis
- Visualizations bring the data to life

**Generated by:** ML Market Intelligence - Data Storytelling System  
**Version:** 1.0  
**Date:** {datetime.now().strftime('%Y-%m-%d')}

"""
        
        # Save master story
        master_file = self.output_dir / f"master_data_story_{datetime.now().strftime('%Y%m%d')}.md"
        with open(master_file, 'w', encoding='utf-8') as f:
            f.write(master_content)
        
        print(f"✅ Master story saved: {master_file}")
        return str(master_file)
    
    def generate_all_stories(self):
        """Generate all data storytelling reports"""
        print("=" * 80)
        print("GENERATING DATA STORYTELLING REPORTS")
        print("=" * 80)
        
        stories = []
        
        # Generate story for each cluster
        for cluster_name, cluster_datasets in self.dataset_clusters.items():
            try:
                story_path = self.generate_cluster_story(cluster_name, cluster_datasets)
                stories.append(story_path)
            except Exception as e:
                print(f"⚠ Error generating story for {cluster_name}: {e}")
        
        # Generate master story
        try:
            master_story = self.generate_master_storytelling_report()
            stories.append(master_story)
        except Exception as e:
            print(f"⚠ Error generating master story: {e}")
        
        print("\n" + "=" * 80)
        print("DATA STORYTELLING GENERATION COMPLETE")
        print("=" * 80)
        print(f"✓ Generated {len(stories)} storytelling reports")
        print(f"✓ Reports saved to: {self.output_dir}")
        
        return stories


if __name__ == '__main__':
    generator = DataStorytellingGenerator()
    generator.generate_all_stories()









































