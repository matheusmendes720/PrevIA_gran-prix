"""
ML Market Intelligence - Export System
Exports reports and data to multiple formats (PDF, Excel, CSV, JSON).
"""

import sys
import os
import json
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

class ExportSystem:
    """Export system for multiple formats."""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.data_dir = project_root / "data" / "ml_market_intelligence"
        self.export_dir = self.data_dir / "exports"
        self.export_dir.mkdir(parents=True, exist_ok=True)
    
    def export_to_csv(self, data: Any, output_path: Path, **kwargs):
        """Export data to CSV."""
        if isinstance(data, pd.DataFrame):
            data.to_csv(output_path, index=kwargs.get("index", False), encoding="utf-8-sig")
        elif isinstance(data, dict):
            # Convert dict to DataFrame
            if isinstance(list(data.values())[0], dict):
                df = pd.DataFrame(data).T
            else:
                df = pd.DataFrame([data])
            df.to_csv(output_path, index=kwargs.get("index", False), encoding="utf-8-sig")
        elif isinstance(data, list):
            df = pd.DataFrame(data)
            df.to_csv(output_path, index=kwargs.get("index", False), encoding="utf-8-sig")
        
        print(f"✅ Exported to CSV: {output_path}")
        return str(output_path)
    
    def export_to_excel(self, data: Dict[str, Any], output_path: Path, **kwargs):
        """Export data to Excel with multiple sheets."""
        try:
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                for sheet_name, sheet_data in data.items():
                    if isinstance(sheet_data, pd.DataFrame):
                        sheet_data.to_excel(writer, sheet_name=sheet_name[:31], index=kwargs.get("index", False))
                    elif isinstance(sheet_data, dict):
                        df = pd.DataFrame([sheet_data])
                        df.to_excel(writer, sheet_name=sheet_name[:31], index=kwargs.get("index", False))
                    elif isinstance(sheet_data, list):
                        df = pd.DataFrame(sheet_data)
                        df.to_excel(writer, sheet_name=sheet_name[:31], index=kwargs.get("index", False))
            
            print(f"✅ Exported to Excel: {output_path}")
            return str(output_path)
        except ImportError:
            print("⚠️  openpyxl not installed. Install with: pip install openpyxl")
            return None
    
    def export_to_json(self, data: Any, output_path: Path, **kwargs):
        """Export data to JSON."""
        indent = kwargs.get("indent", 2)
        ensure_ascii = kwargs.get("ensure_ascii", False)
        
        if isinstance(data, pd.DataFrame):
            data.to_json(output_path, orient='records', indent=indent, force_ascii=not ensure_ascii)
        else:
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=indent, ensure_ascii=ensure_ascii, default=str)
        
        print(f"✅ Exported to JSON: {output_path}")
        return str(output_path)
    
    def export_to_pdf(self, markdown_path: Path, output_path: Path, **kwargs):
        """Export Markdown report to PDF."""
        try:
            import markdown
            from weasyprint import HTML, CSS
            
            # Read markdown
            with open(markdown_path, "r", encoding="utf-8") as f:
                md_content = f.read()
            
            # Convert to HTML
            html_content = markdown.markdown(md_content, extensions=['tables', 'fenced_code'])
            
            # Add CSS styling
            css = CSS(string="""
                @page {
                    size: A4;
                    margin: 2cm;
                }
                body {
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                }
                h1, h2, h3 {
                    color: #333;
                }
                table {
                    border-collapse: collapse;
                    width: 100%;
                    margin: 1em 0;
                }
                th, td {
                    border: 1px solid #ddd;
                    padding: 8px;
                    text-align: left;
                }
                th {
                    background-color: #f2f2f2;
                }
            """)
            
            # Generate PDF
            HTML(string=html_content).write_pdf(output_path, stylesheets=[css])
            
            print(f"✅ Exported to PDF: {output_path}")
            return str(output_path)
        except ImportError:
            print("⚠️  Required packages not installed. Install with: pip install markdown weasyprint")
            return None
    
    def export_all_reports(self, formats: List[str] = ["csv", "json", "excel"]):
        """Export all reports to specified formats."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results = {}
        
        # Find all result JSON files
        result_files = [
            self.data_dir / "phase_1_mvp" / "reports" / "phase_1_mvp_enhanced_results.json",
            self.data_dir / "phase_2_expansion" / "reports" / "phase_2_expansion_results.json",
            self.data_dir / "phase_3_complete" / "reports" / "phase_3_complete_results.json",
        ]
        
        for result_file in result_files:
            if result_file.exists():
                try:
                    with open(result_file, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    
                    phase_name = result_file.parent.parent.name
                    
                    for fmt in formats:
                        if fmt == "csv":
                            # Export datasets to CSV
                            if "datasets" in data:
                                datasets = data["datasets"]
                                if isinstance(datasets, dict):
                                    df = pd.DataFrame(datasets).T
                                    output_path = self.export_dir / f"{phase_name}_datasets_{timestamp}.csv"
                                    self.export_to_csv(df, output_path)
                                    results[f"{phase_name}_csv"] = str(output_path)
                        
                        elif fmt == "json":
                            output_path = self.export_dir / f"{phase_name}_{timestamp}.json"
                            self.export_to_json(data, output_path)
                            results[f"{phase_name}_json"] = str(output_path)
                        
                        elif fmt == "excel":
                            # Create Excel with multiple sheets
                            excel_data = {
                                "Summary": pd.DataFrame([{
                                    "phase": phase_name,
                                    "timestamp": data.get("start_time", ""),
                                    "total_datasets": len(data.get("datasets", {}))
                                }]),
                                "Datasets": pd.DataFrame(data.get("datasets", {})).T if isinstance(data.get("datasets", {}), dict) else pd.DataFrame()
                            }
                            output_path = self.export_dir / f"{phase_name}_{timestamp}.xlsx"
                            result = self.export_to_excel(excel_data, output_path)
                            if result:
                                results[f"{phase_name}_excel"] = result
                
                except Exception as e:
                    print(f"⚠️  Error exporting {result_file}: {e}")
        
        return results
    
    def export_markdown_to_pdf(self, markdown_dir: Path = None):
        """Export all Markdown reports to PDF."""
        if markdown_dir is None:
            markdown_dir = self.data_dir / "custom_reports"
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results = []
        
        # Find all markdown files
        for md_file in markdown_dir.rglob("*.md"):
            try:
                pdf_path = self.export_dir / f"{md_file.stem}_{timestamp}.pdf"
                result = self.export_to_pdf(md_file, pdf_path)
                if result:
                    results.append(result)
            except Exception as e:
                print(f"⚠️  Error exporting {md_file}: {e}")
        
        return results


if __name__ == '__main__':
    exporter = ExportSystem()
    
    # Export all reports
    print("📤 Exporting all reports...")
    results = exporter.export_all_reports(formats=["csv", "json", "excel"])
    
    print(f"\n✅ Export complete! {len(results)} files exported.")
    print(f"📁 Export directory: {exporter.export_dir}")






































