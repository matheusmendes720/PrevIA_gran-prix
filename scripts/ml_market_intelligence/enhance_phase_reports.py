"""
Enhance Phase-Specific Reports
Enhance all phase-specific reports with diagrams, plots, and storytelling
"""
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
os.chdir(project_root)
sys.path.insert(0, str(project_root))

from scripts.ml_market_intelligence.enhanced_report_generator import EnhancedReportGenerator


def main():
    """Enhance phase-specific reports"""
    print("=" * 80)
    print("ENHANCING PHASE-SPECIFIC REPORTS")
    print("=" * 80)
    
    generator = EnhancedReportGenerator()
    base_dir = generator.base_reports_dir
    
    # Find all phase reports
    import re
    phase_reports = []
    
    # Check base directory for phase reports (they might be saved there)
    for phase_file in base_dir.glob('phase_*.md'):
        if phase_file.is_file() and 'enhanced' not in phase_file.stem and 'storytelling' not in phase_file.stem:
            phase_num = re.search(r'phase[_\s:]?(\d)', phase_file.stem.lower())
            if phase_num:
                phase_reports.append({
                    'path': phase_file,
                    'type': f"phase_{phase_num.group(1)}",
                    'category': 'phase_specific'
                })
    
    # Also check phase_specific directory
    phase_specific_dir = base_dir / 'phase_specific'
    if phase_specific_dir.exists():
        for phase_file in phase_specific_dir.glob('*.md'):
            if phase_file.is_file() and 'enhanced' not in phase_file.stem and 'storytelling' not in phase_file.stem:
                phase_num = re.search(r'phase[_\s:]?(\d)', phase_file.stem.lower())
                if phase_num:
                    # Avoid duplicates
                    if not any(p['path'] == phase_file for p in phase_reports):
                        phase_reports.append({
                            'path': phase_file,
                            'type': f"phase_{phase_num.group(1)}",
                            'category': 'phase_specific'
                        })
    
    print(f"\nFound {len(phase_reports)} phase reports to enhance\n")
    
    enhanced_count = 0
    storytelling_count = 0
    
    for mapping in phase_reports:
        try:
            original_path = mapping['path']
            report_type = mapping['type']
            category = mapping['category']
            
            print(f"Enhancing: {original_path.name}")
            
            # Enhance report
            enhanced_content, storytelling_content = generator.enhance_report(
                original_path, report_type, category
            )
            
            # Save enhanced version
            enhanced_path = generator.save_enhanced_report(
                enhanced_content, original_path, category
            )
            enhanced_count += 1
            print(f"  ✅ Enhanced: {enhanced_path.name}")
            
            # Save storytelling version
            storytelling_path = generator.save_storytelling_report(
                storytelling_content, original_path, category
            )
            storytelling_count += 1
            print(f"  📖 Storytelling: {storytelling_path.name}")
            
        except Exception as e:
            print(f"  ❌ Error: {str(e)}")
    
    print("\n" + "=" * 80)
    print(f"ENHANCEMENT COMPLETE!")
    print(f"✅ Enhanced: {enhanced_count}")
    print(f"📖 Storytelling: {storytelling_count}")
    print("=" * 80)


if __name__ == '__main__':
    main()

