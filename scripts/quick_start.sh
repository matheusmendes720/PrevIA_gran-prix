#!/bin/bash
# Quick Start Script for Tower Location System
# Linux/Mac Shell Script

echo "========================================"
echo "Nova Corrente Tower Location System"
echo "Quick Start"
echo "========================================"
echo ""

echo "[1/3] Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 not found!"
    echo "Please install Python 3.8+ and try again."
    exit 1
fi
echo "OK: Python found"
echo ""

echo "[2/3] Installing dependencies..."
pip3 install -q pandas numpy requests openpyxl
echo "OK: Dependencies installed"
echo ""

echo "[3/3] Running tower location system..."
echo ""
python3 scripts/maximize_tower_coverage.py

echo ""
echo "========================================"
echo "Complete! Check data/outputs/tower_locations/ for results"
echo "========================================"

