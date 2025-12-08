"""
Integration module for manual research assets
Integrates research methodologies from assets folder into automated pipeline
"""

import logging
from pathlib import Path
from typing import Dict, List, Optional
import pandas as pd

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).parent.parent
ASSETS_DIR = PROJECT_ROOT / "nova-corrente-workspace" / "feature-engineering" / "bifurcation-a-data-integration" / "features" / "towers" / "assets"
RESEARCH_DIR = PROJECT_ROOT / "data" / "research"


class ResearchAssetIntegrator:
    """Integrate manual research findings with automated data"""
    
    def __init__(self):
        self.assets_dir = ASSETS_DIR
        self.research_dir = RESEARCH_DIR
        self.research_dir.mkdir(parents=True, exist_ok=True)
        
        # Known Nova Corrente locations from research guides
        self.known_locations = {
            'headquarters': {
                'name': 'Nova Corrente Headquarters',
                'address': 'Rua Frederico Simões, 1513',
                'city': 'Salvador',
                'state': 'BA',
                'coordinates': (-12.9714, -38.5014),  # Approximate
                'type': 'headquarters',
                'verified': True
            },
            'paulo_afonso': {
                'name': 'Paulo Afonso Fiber Project',
                'city': 'Paulo Afonso',
                'state': 'BA',
                'coordinates': (-9.4061, -38.2147),
                'type': 'project',
                'verified': True
            },
            'fortaleza_training': {
                'name': 'Fortaleza Training Center',
                'city': 'Fortaleza',
                'state': 'CE',
                'coordinates': (-3.7319, -38.5269),
                'type': 'training_center',
                'verified': True
            },
            'rio_training': {
                'name': 'Rio de Janeiro Training Center',
                'city': 'Rio de Janeiro',
                'state': 'RJ',
                'coordinates': (-22.9068, -43.1729),
                'type': 'training_center',
                'verified': True
            },
            'belo_horizonte_workshop': {
                'name': 'Belo Horizonte Workshop',
                'city': 'Belo Horizonte',
                'state': 'MG',
                'coordinates': (-19.9167, -43.9345),
                'type': 'workshop',
                'verified': True
            },
            'curitiba_workshop': {
                'name': 'Curitiba Workshop',
                'city': 'Curitiba',
                'state': 'PR',
                'coordinates': (-25.4290, -49.2671),
                'type': 'workshop',
                'verified': True
            }
        }
        
        # Research data sources from guides
        self.research_sources = {
            'anatel_portal': 'https://dados.gov.br/',
            'anatel_maps': 'https://informacoes.anatel.gov.br/painels/',
            'mapadastorres': 'https://mapadastorres.com',
            'nova_corrente_website': 'https://www.novacorrente.ind.br/',
            'linkedin': 'linkedin.com/company/nova-corrente',
            'instagram': '@novacorrente',
            'facebook': 'Nova Corrente Official Page'
        }
    
    def load_manual_research_data(self) -> pd.DataFrame:
        """
        Load manually collected research data from research directory
        
        Expected files:
        - research/master_locations.xlsx
        - research/anatel_data.csv
        - research/research_notes.md
        """
        logger.info("Loading manual research data...")
        
        manual_data = []
        
        # Load from master spreadsheet if exists
        master_file = self.research_dir / "master_locations.xlsx"
        if master_file.exists():
            try:
                df = pd.read_excel(master_file)
                manual_data.append(df)
                logger.info(f"✓ Loaded {len(df)} locations from master spreadsheet")
            except Exception as e:
                logger.warning(f"Could not load master spreadsheet: {str(e)}")
        
        # Load from ANATEL research data if exists
        anatel_file = self.research_dir / "anatel_data.csv"
        if anatel_file.exists():
            try:
                df = pd.read_csv(anatel_file)
                manual_data.append(df)
                logger.info(f"✓ Loaded {len(df)} locations from ANATEL research data")
            except Exception as e:
                logger.warning(f"Could not load ANATEL research data: {str(e)}")
        
        # Add known locations
        known_df = pd.DataFrame(list(self.known_locations.values()))
        if not known_df.empty:
            manual_data.append(known_df)
            logger.info(f"✓ Added {len(known_df)} known locations")
        
        if manual_data:
            combined = pd.concat(manual_data, ignore_index=True)
            logger.info(f"✓ Total manual research data: {len(combined)} locations")
            return combined
        
        logger.info("No manual research data found - using known locations only")
        return pd.DataFrame(list(self.known_locations.values()))
    
    def enrich_with_research_data(self, towers_df: pd.DataFrame) -> pd.DataFrame:
        """
        Enrich automated tower data with manual research findings
        
        Args:
            towers_df: DataFrame with automated tower data
            
        Returns:
            Enriched DataFrame with research data merged
        """
        logger.info("Enriching with manual research data...")
        
        research_df = self.load_manual_research_data()
        
        if research_df.empty:
            logger.warning("No research data available for enrichment")
            return towers_df
        
        # Add research flags
        towers_df['has_research_data'] = False
        towers_df['research_source'] = None
        towers_df['research_verified'] = False
        
        # Try to match research data to towers by location
        # (simplified matching - in production, use spatial matching)
        if 'latitude' in research_df.columns and 'longitude' in research_df.columns:
            # Add research locations as additional towers if not already present
            research_towers = research_df[
                research_df['latitude'].notna() & 
                research_df['longitude'].notna()
            ].copy()
            
            if not research_towers.empty:
                # Mark research data
                research_towers['data_source'] = 'Manual Research'
                research_towers['has_research_data'] = True
                research_towers['research_verified'] = research_towers.get('verified', False)
                
                # Combine with automated data
                enriched = pd.concat([towers_df, research_towers], ignore_index=True)
                logger.info(f"✓ Enriched with {len(research_towers)} research locations")
                return enriched
        
        return towers_df
    
    def get_research_checklist_status(self) -> Dict[str, bool]:
        """
        Check status of research checklist items
        
        Returns:
            Dictionary with checklist status
        """
        checklist = {
            'anatel_data_downloaded': (self.research_dir / "anatel_data.csv").exists(),
            'master_spreadsheet_exists': (self.research_dir / "master_locations.xlsx").exists(),
            'research_notes_exists': (self.research_dir / "research_notes.md").exists(),
            'heatmap_created': (self.research_dir / "location_heatmap.html").exists(),
            'sources_documented': (self.research_dir / "sources.md").exists(),
        }
        
        return checklist
    
    def generate_research_integration_report(self, towers_df: pd.DataFrame) -> Dict:
        """
        Generate report on research data integration
        
        Args:
            towers_df: Enriched tower DataFrame
            
        Returns:
            Dictionary with integration statistics
        """
        report = {
            'total_towers': len(towers_df),
            'automated_towers': len(towers_df[towers_df.get('data_source') != 'Manual Research']),
            'research_towers': len(towers_df[towers_df.get('data_source') == 'Manual Research']),
            'verified_towers': len(towers_df[towers_df.get('research_verified') == True]),
            'known_locations_added': len(self.known_locations),
            'research_checklist': self.get_research_checklist_status(),
            'research_sources': self.research_sources,
        }
        
        return report


def integrate_research_assets(towers_df: pd.DataFrame) -> pd.DataFrame:
    """
    Main function to integrate research assets with automated data
    
    Args:
        towers_df: DataFrame with automated tower data
        
    Returns:
        Enriched DataFrame with research data
    """
    integrator = ResearchAssetIntegrator()
    enriched = integrator.enrich_with_research_data(towers_df)
    
    # Generate integration report
    report = integrator.generate_research_integration_report(enriched)
    
    logger.info("=" * 80)
    logger.info("RESEARCH ASSET INTEGRATION COMPLETE")
    logger.info("=" * 80)
    logger.info(f"Total towers: {report['total_towers']}")
    logger.info(f"Automated: {report['automated_towers']}")
    logger.info(f"Research: {report['research_towers']}")
    logger.info(f"Verified: {report['verified_towers']}")
    
    return enriched


if __name__ == '__main__':
    # Example usage
    import sys
    sys.path.append(str(Path(__file__).parent))
    from extract_tower_locations import TowerLocationExtractor
    
    # Load automated data
    extractor = TowerLocationExtractor()
    automated_df = extractor.consolidate_all_locations()
    
    # Integrate research assets
    enriched_df = integrate_research_assets(automated_df)
    
    print(f"\nEnriched DataFrame: {len(enriched_df)} towers")
    print(f"Research data integrated: {len(enriched_df[enriched_df.get('data_source') == 'Manual Research'])}")

