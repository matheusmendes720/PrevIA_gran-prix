# Research Asset Integration Guide

## Overview

This guide explains how to integrate manual research findings with automated tower location data to achieve maximum coverage and reliability.

## Research Assets Available

The assets folder contains comprehensive research guides:

1. **MANUAL_RESEARCH_GUIDE.md** - 12-section deep research guide
2. **QUICK_ACTION_CHECKLIST.md** - 30-minute parallel research plan
3. **QUICK_REFERENCE_CARD.md** - Quick reference for research tasks
4. **INDEX_UPDATED.md** - Complete navigation guide

## Integration Points

### 1. Manual Research Data Collection

While scripts run, follow the research guides to collect:

- **ANATEL Official Data**: Download from dados.gov.br
- **Social Media Intelligence**: Instagram, LinkedIn, Facebook
- **Company Information**: Website, news, announcements
- **Mapping Tools**: ANATEL maps, Mapadastorres, Google Maps
- **Cross-Reference**: Multiple source validation

### 2. Data Storage Structure

Save your research data in:
```
data/research/
├── anatel_data.csv              # Downloaded ANATEL CSV files
├── master_locations.xlsx        # Your compiled spreadsheet
├── location_heatmap.html        # Google My Maps export
├── research_notes.md            # Your findings
└── sources.md                   # References and URLs
```

### 3. Automatic Integration

The `integrate_research_assets.py` module automatically:

- Loads manual research data from `data/research/`
- Merges with automated tower data
- Adds known Nova Corrente locations
- Flags verified vs unverified data
- Generates integration reports

### 4. Known Locations Included

The system automatically includes these verified locations:

- **Headquarters**: Salvador, BA (Rua Frederico Simões, 1513)
- **Paulo Afonso Project**: Paulo Afonso, BA (Fiber project)
- **Training Centers**: Fortaleza, CE and Rio de Janeiro, RJ
- **Workshops**: Belo Horizonte, MG and Curitiba, PR

## Usage

### Basic Integration

```python
from integrate_research_assets import integrate_research_assets

# After loading automated data
enriched_df = integrate_research_assets(automated_towers_df)
```

### Check Research Status

```python
from integrate_research_assets import ResearchAssetIntegrator

integrator = ResearchAssetIntegrator()
checklist = integrator.get_research_checklist_status()

print("Research Checklist:")
for item, status in checklist.items():
    print(f"  {item}: {'✓' if status else '✗'}")
```

### Generate Integration Report

```python
report = integrator.generate_research_integration_report(enriched_df)
print(f"Total towers: {report['total_towers']}")
print(f"Research towers: {report['research_towers']}")
print(f"Verified towers: {report['verified_towers']}")
```

## Research Workflow

### Step 1: Run Automated Scripts
```bash
python scripts/maximize_tower_coverage.py
```

### Step 2: Parallel Manual Research
While scripts run, follow `QUICK_ACTION_CHECKLIST.md`:
- Download ANATEL data
- Check social media
- Cross-reference sources
- Build verification database

### Step 3: Save Research Data
Save your findings in `data/research/` following the structure above.

### Step 4: Re-run Integration
The integration happens automatically, but you can re-run:
```bash
python scripts/integrate_research_assets.py
```

## Research Sources

### Official Data
- **ANATEL Portal**: https://dados.gov.br/
- **ANATEL Maps**: https://informacoes.anatel.gov.br/painels/
- **Mapadastorres**: https://mapadastorres.com

### Company Sources
- **Website**: https://www.novacorrente.ind.br/
- **LinkedIn**: linkedin.com/company/nova-corrente
- **Instagram**: @novacorrente
- **Facebook**: Nova Corrente Official Page

## Benefits

1. **Maximum Coverage**: Automated + Manual = Complete picture
2. **Data Quality**: Multiple source validation
3. **Verification**: Flags for verified vs unverified data
4. **Comprehensive**: All known locations included
5. **Reliable**: Cross-referenced intelligence

## Next Steps

1. Read `MANUAL_RESEARCH_GUIDE.md` for detailed research procedures
2. Follow `QUICK_ACTION_CHECKLIST.md` for 30-minute research plan
3. Save research data in `data/research/`
4. Run integration to combine automated + manual data
5. Generate final comprehensive reports

