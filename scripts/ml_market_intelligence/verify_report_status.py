"""Verify comprehensive report status"""
from pathlib import Path

report_path = Path("data/ml_market_intelligence/custom_reports/COMPREHENSIVE_STRATEGIC_OPERATIONAL_INSIGHTS_FULL_TECHNICAL_DUMP.md")

if report_path.exists():
    content = report_path.read_text(encoding='utf-8')
    size_mb = report_path.stat().st_size / (1024*1024)
    
    print(f"✅ Report Status:")
    print(f"   File size: {size_mb:.2f} MB")
    print(f"   Total lines: {len(content.splitlines())}")
    print(f"   Visualizations embedded: {content.count('data:image/png;base64')}")
    print(f"   Business rules section: {'BUSINESS RULES' in content}")
    print(f"   Lead time section: {'LEAD TIME' in content}")
    print(f"   SLA section: {'SLA' in content}")
    print(f"   Total slides: {content.count('# SLIDE')}")
    print(f"\n✅ Sections included:")
    print(f"   - Business Rules & Operational Insights: {'SLIDE 21' in content}")
    print(f"   - Visualization Gallery: {'SLIDE 22' in content}")
    print(f"   - Lead Time Calculations: {'REORDER POINT' in content}")
    print(f"   - SLA Penalty Calculations: {'SLA penalty' in content}")
    print(f"   - Cost Impact Analysis: {'Cost Impact' in content}")
else:
    print("❌ Report not found!")


































