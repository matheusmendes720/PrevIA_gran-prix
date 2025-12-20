"""
Validation script for ML Market Intelligence report enhancements.
Checks that all reports are properly enhanced and validates content.
"""

import sys
import os
from pathlib import Path
from typing import Dict, List, Tuple
import json

# Add project root to path
project_root = Path(__file__).parent.parent.parent
os.chdir(project_root)
sys.path.insert(0, str(project_root))


class EnhancementValidator:
    """Validate enhanced reports"""
    
    def __init__(self):
        self.project_root = project_root
        self.base_reports_dir = project_root / 'data' / 'ml_market_intelligence' / 'custom_reports'
        self.enhanced_dir = self.base_reports_dir / 'enhanced'
        self.storytelling_dir = self.base_reports_dir / 'storytelling'
        
        self.validation_results = {
            'enhanced_reports': {'found': 0, 'valid': 0, 'errors': []},
            'storytelling_reports': {'found': 0, 'valid': 0, 'errors': []},
            'diagrams': {'data_flow': 0, 'process_flow': 0, 'clusters': 0, 'timeline': 0, 'architecture': 0},
            'business_metrics': {'found': 0, 'valid': 0, 'errors': []},
            'embedded_plots': {'found': 0, 'valid': 0, 'errors': []}
        }
    
    def validate_enhanced_report(self, report_path: Path) -> Tuple[bool, List[str]]:
        """Validate a single enhanced report"""
        errors = []
        
        try:
            content = report_path.read_text(encoding='utf-8')
            
            # Check for Mermaid diagrams
            if '```mermaid' not in content:
                errors.append("No Mermaid diagrams found")
            else:
                # Count diagram types
                if 'graph' in content or 'flowchart' in content:
                    if 'Data Flow' in content or 'data flow' in content.lower():
                        self.validation_results['diagrams']['data_flow'] += 1
                    if 'Process' in content or 'process' in content.lower():
                        self.validation_results['diagrams']['process_flow'] += 1
                    if 'Cluster' in content or 'cluster' in content.lower():
                        self.validation_results['diagrams']['clusters'] += 1
                    if 'Timeline' in content or 'timeline' in content.lower():
                        self.validation_results['diagrams']['timeline'] += 1
                    if 'Architecture' in content or 'architecture' in content.lower():
                        self.validation_results['diagrams']['architecture'] += 1
            
            # Check for embedded plots
            if 'data:image/png;base64,' in content:
                plot_count = content.count('data:image/png;base64,')
                self.validation_results['embedded_plots']['found'] += plot_count
                self.validation_results['embedded_plots']['valid'] += plot_count
            else:
                # Not an error, plots are optional
                pass
            
            # Check for business metrics
            if 'Business Impact' in content or 'ROI' in content or 'Financial Impact' in content:
                self.validation_results['business_metrics']['found'] += 1
                if 'Total Annual Savings' in content or 'ROI:' in content:
                    self.validation_results['business_metrics']['valid'] += 1
                else:
                    errors.append("Business metrics section incomplete")
            
            # Check for original content
            if 'Original Report Content' not in content and len(content) < 1000:
                errors.append("Report seems too short or missing original content")
            
            # Check file size (should be substantial if enhanced)
            if report_path.stat().st_size < 10000:  # Less than 10KB
                errors.append(f"Report file too small ({report_path.stat().st_size} bytes)")
            
            return len(errors) == 0, errors
            
        except Exception as e:
            errors.append(f"Error reading file: {str(e)}")
            return False, errors
    
    def validate_storytelling_report(self, report_path: Path) -> Tuple[bool, List[str]]:
        """Validate a single storytelling report"""
        errors = []
        
        try:
            content = report_path.read_text(encoding='utf-8')
            
            # Check for storytelling elements
            storytelling_keywords = [
                'The Journey', 'The Discovery', 'The Evidence', 
                'The Impact', 'The Path Forward', 'Business Value'
            ]
            
            found_keywords = sum(1 for keyword in storytelling_keywords if keyword in content)
            if found_keywords < 3:
                errors.append(f"Missing storytelling elements (found {found_keywords}/6)")
            
            # Check for narrative style (should have more prose than technical)
            if content.count('.') < 50:  # Rough check for narrative content
                errors.append("Report seems too technical, missing narrative style")
            
            # Check file size
            if report_path.stat().st_size < 5000:  # Less than 5KB
                errors.append(f"Report file too small ({report_path.stat().st_size} bytes)")
            
            return len(errors) == 0, errors
            
        except Exception as e:
            errors.append(f"Error reading file: {str(e)}")
            return False, errors
    
    def validate_all(self) -> Dict:
        """Validate all enhanced and storytelling reports"""
        print("=" * 80)
        print("VALIDATING ENHANCED REPORTS")
        print("=" * 80)
        print()
        
        # Validate enhanced reports
        print("Validating enhanced reports...")
        if self.enhanced_dir.exists():
            for report_path in self.enhanced_dir.rglob('*.md'):
                if 'index' not in report_path.stem.lower():
                    self.validation_results['enhanced_reports']['found'] += 1
                    is_valid, errors = self.validate_enhanced_report(report_path)
                    if is_valid:
                        self.validation_results['enhanced_reports']['valid'] += 1
                    else:
                        self.validation_results['enhanced_reports']['errors'].append({
                            'file': str(report_path.relative_to(self.project_root)),
                            'errors': errors
                        })
        
        # Validate storytelling reports
        print("Validating storytelling reports...")
        if self.storytelling_dir.exists():
            for report_path in self.storytelling_dir.rglob('*.md'):
                if 'index' not in report_path.stem.lower():
                    self.validation_results['storytelling_reports']['found'] += 1
                    is_valid, errors = self.validate_storytelling_report(report_path)
                    if is_valid:
                        self.validation_results['storytelling_reports']['valid'] += 1
                    else:
                        self.validation_results['storytelling_reports']['errors'].append({
                            'file': str(report_path.relative_to(self.project_root)),
                            'errors': errors
                        })
        
        return self.validation_results
    
    def print_results(self):
        """Print validation results"""
        print()
        print("=" * 80)
        print("VALIDATION RESULTS")
        print("=" * 80)
        print()
        
        # Enhanced reports
        enhanced = self.validation_results['enhanced_reports']
        print(f"Enhanced Reports:")
        print(f"  Found: {enhanced['found']}")
        print(f"  Valid: {enhanced['valid']}")
        print(f"  Errors: {len(enhanced['errors'])}")
        if enhanced['errors']:
            print("  Error Details:")
            for error in enhanced['errors'][:5]:  # Show first 5
                print(f"    - {error['file']}: {', '.join(error['errors'])}")
        print()
        
        # Storytelling reports
        storytelling = self.validation_results['storytelling_reports']
        print(f"Storytelling Reports:")
        print(f"  Found: {storytelling['found']}")
        print(f"  Valid: {storytelling['valid']}")
        print(f"  Errors: {len(storytelling['errors'])}")
        if storytelling['errors']:
            print("  Error Details:")
            for error in storytelling['errors'][:5]:  # Show first 5
                print(f"    - {error['file']}: {', '.join(error['errors'])}")
        print()
        
        # Diagrams
        diagrams = self.validation_results['diagrams']
        print(f"Mermaid Diagrams Found:")
        print(f"  Data Flow: {diagrams['data_flow']}")
        print(f"  Process Flow: {diagrams['process_flow']}")
        print(f"  Clusters: {diagrams['clusters']}")
        print(f"  Timeline: {diagrams['timeline']}")
        print(f"  Architecture: {diagrams['architecture']}")
        print()
        
        # Business metrics
        metrics = self.validation_results['business_metrics']
        print(f"Business Metrics:")
        print(f"  Reports with Metrics: {metrics['found']}")
        print(f"  Valid Metrics: {metrics['valid']}")
        if metrics['errors']:
            print(f"  Errors: {len(metrics['errors'])}")
        print()
        
        # Embedded plots
        plots = self.validation_results['embedded_plots']
        print(f"Embedded Plots:")
        print(f"  Total Plots Found: {plots['found']}")
        print(f"  Valid Plots: {plots['valid']}")
        print()
        
        # Summary
        total_reports = enhanced['found'] + storytelling['found']
        total_valid = enhanced['valid'] + storytelling['valid']
        success_rate = (total_valid / total_reports * 100) if total_reports > 0 else 0
        
        print("=" * 80)
        print("SUMMARY")
        print("=" * 80)
        print(f"Total Reports: {total_reports}")
        print(f"Valid Reports: {total_valid}")
        print(f"Success Rate: {success_rate:.1f}%")
        print()
        
        if total_valid == total_reports and total_reports > 0:
            print("[OK] All reports validated successfully!")
        elif total_reports == 0:
            print("[WARNING] No reports found to validate")
        else:
            print(f"[WARNING] {total_reports - total_valid} reports have validation errors")
        print()
    
    def save_results(self, output_path: Path = None):
        """Save validation results to JSON"""
        if output_path is None:
            output_path = self.base_reports_dir / 'validation_results.json'
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.validation_results, f, indent=2, ensure_ascii=False)
        
        print(f"[FILE] Validation results saved to: {output_path}")


def main():
    """Main execution"""
    validator = EnhancementValidator()
    results = validator.validate_all()
    validator.print_results()
    validator.save_results()
    
    return results


if __name__ == '__main__':
    main()



































