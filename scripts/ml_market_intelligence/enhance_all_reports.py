"""
Enhance All Reports
Main script to enhance all ML Market Intelligence reports with Mermaid diagrams,
embedded plots, and storytelling narratives.
"""
import os
import sys
from pathlib import Path
import json
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent.parent
os.chdir(project_root)
sys.path.insert(0, str(project_root))

from scripts.ml_market_intelligence.enhanced_report_generator import EnhancedReportGenerator


def main():
    """Main execution function"""
    print("=" * 80)
    print("ML MARKET INTELLIGENCE - REPORT ENHANCEMENT")
    print("=" * 80)
    print(f"\nStarting enhancement process at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Initialize generator
    generator = EnhancedReportGenerator()
    
    # Enhance all reports
    print("Enhancing all reports...")
    print("-" * 80)
    
    results = generator.enhance_all_reports()
    
    # Print summary
    print("\n" + "=" * 80)
    print("ENHANCEMENT SUMMARY")
    print("=" * 80)
    print(f"\n[OK] Enhanced Reports: {len(results['enhanced'])}")
    print(f"[STORY] Storytelling Reports: {len(results['storytelling'])}")
    print(f"[ERROR] Errors: {len(results['errors'])}")
    
    if results['errors']:
        print("\nErrors encountered:")
        for error in results['errors']:
            print(f"  - {error}")
    
    print("\n" + "=" * 80)
    print("ENHANCED REPORTS LOCATION")
    print("=" * 80)
    print(f"\nEnhanced reports: {generator.enhanced_dir}")
    print(f"Storytelling reports: {generator.storytelling_dir}")
    
    # Save results summary
    results_file = generator.base_reports_dir / 'enhancement_results.json'
    with open(results_file, 'w', encoding='utf-8') as f:
        json.dump({
            'timestamp': datetime.now().isoformat(),
            'enhanced_count': len(results['enhanced']),
            'storytelling_count': len(results['storytelling']),
            'error_count': len(results['errors']),
            'enhanced_files': results['enhanced'],
            'storytelling_files': results['storytelling'],
            'errors': results['errors']
        }, f, indent=2, ensure_ascii=False)
    
    print(f"\n[FILE] Results summary saved to: {results_file}")
    print("\n" + "=" * 80)
    print("ENHANCEMENT COMPLETE!")
    print("=" * 80)


if __name__ == '__main__':
    main()



