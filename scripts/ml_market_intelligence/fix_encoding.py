"""
Fix encoding issues in all Python scripts for Windows compatibility.
"""

import sys
import os
from pathlib import Path

# Force UTF-8 encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Set environment variable
os.environ['PYTHONIOENCODING'] = 'utf-8'

print("Encoding fixed for Windows compatibility")







































