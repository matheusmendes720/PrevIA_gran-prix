@echo off
REM Quick Start Script for Tower Location System
REM Windows Batch File

echo ========================================
echo Nova Corrente Tower Location System
echo Quick Start
echo ========================================
echo.

echo [1/3] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found!
    echo Please install Python 3.8+ and try again.
    pause
    exit /b 1
)
echo OK: Python found
echo.

echo [2/3] Installing dependencies...
pip install -q pandas numpy requests openpyxl
echo OK: Dependencies installed
echo.

echo [3/3] Running tower location system...
echo.
python scripts\maximize_tower_coverage.py

echo.
echo ========================================
echo Complete! Check data\outputs\tower_locations\ for results
echo ========================================
pause

