"""
Fix emoji encoding issues in phase-specific reports
Replaces emojis in print statements with text alternatives
"""
import re
from pathlib import Path

# Fix generate_phase_specific_reports.py
phase_file = Path(__file__).parent / 'generate_phase_specific_reports.py'
if phase_file.exists():
    with open(phase_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace emojis in print statements only
    replacements = {
        '✅': '[OK]',
        '❌': '[ERROR]',
        '📁': '[DIR]',
        '📊': '[CHART]',
    }
    
    # Only replace in print statements
    lines = content.split('\n')
    fixed_lines = []
    for line in lines:
        if 'print(' in line or 'logger.' in line:
            for emoji, replacement in replacements.items():
                line = line.replace(emoji, replacement)
        fixed_lines.append(line)
    
    with open(phase_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(fixed_lines))
    
    print(f"[OK] Fixed emoji encoding in {phase_file.name}")

print("[OK] Emoji encoding fixes complete")

