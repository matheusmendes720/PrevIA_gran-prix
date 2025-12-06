# QUICK START GUIDE

## Installation Steps

### 1. Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Git

### 2. Clone or Download the Project

```bash
git clone https://github.com/yourusername/novacorrente-towers.git
cd novacorrente-towers
```

### 3. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment

```bash
# Copy the example configuration
cp .env.example .env

# Edit .env with your settings (optional - defaults work fine)
# nano .env   # or use your preferred editor
```

### 6. Run the Pipeline

#### Full Pipeline (Fetch → Process → Report → Visualize)
```bash
python main.py
```

#### Fetch Data Only
```bash
python main.py --mode fetch
```

#### Process Data Only
```bash
python main.py --mode process
```

#### Fetch Specific States
```bash
python main.py --states SP RJ BA
```

#### Custom Output Formats
```bash
python main.py --format csv geojson excel pdf
```

#### Verbose Logging
```bash
python main.py --loglevel DEBUG
```

## Output Files

After running, check these directories:

```
data/
├── raw/                          # Raw fetched data
│   └── towers_raw_*.csv
├── processed/                    # Processed and organized data
│   ├── towers_*.csv             # Data by state
│   ├── towers_all_*.csv         # Complete dataset
│   └── towers_*.geojson         # GeoJSON format
└── outputs/
    └── visualizations/           # Maps and charts
        ├── map_*.html           # Interactive maps
        └── chart_*.png          # Statistical charts
```

## Example Workflows

### Workflow 1: Quick Report for São Paulo
```bash
python main.py --states SP --format csv excel
```

Output: `data/processed/towers_SP_*.csv` and corresponding Excel file

### Workflow 2: Full Brazil Visualization
```bash
python main.py --mode full
```

Output: Maps and charts for all 5 regions in `data/outputs/visualizations/`

### Workflow 3: Development/Testing
```bash
ENV=development python main.py --loglevel DEBUG --batch-size 100
```

### Workflow 4: Scheduled Daily Report
```bash
# Add to crontab (Linux/macOS)
0 2 * * * cd /path/to/novacorrente-towers && python main.py >> logs/daily_report.log 2>&1

# Or use Windows Task Scheduler
```

## Data Organization

### By State
```
Towers organized in CSV files:
- towers_SP_20241205_120000.csv
- towers_RJ_20241205_120000.csv
- towers_BA_20241205_120000.csv
...
```

### By Region
Groups of states:
- **North**: AC, AP, AM, PA, RO, RR, TO
- **Northeast**: AL, BA, CE, MA, PB, PE, PI, RN, SE
- **Midwest**: DF, GO, MS, MT
- **Southeast**: ES, MG, RJ, SP
- **South**: PR, RS, SC

### Data Format

Each tower record includes:
```
tower_id          - Unique identifier
latitude          - Geographic latitude (6 decimal places)
longitude         - Geographic longitude (6 decimal places)
state_code        - Two-letter state code (UF)
state_name        - Full state name in Portuguese
region            - Brazilian region
municipality      - City/municipality name
operator          - Telecom operator (Claro, Vivo, TIM, Oi, etc.)
maintenance_provider - Nova Corrente
height_meters     - Tower height
last_maintenance  - Last maintenance date
status            - Tower status (Active/Inactive)
```

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'pandas'"
**Solution**: Install dependencies
```bash
pip install -r requirements.txt
```

### Issue: "No towers found for state"
**Solution**: Check if state code is valid
- Valid state codes: AC, AL, AP, AM, BA, CE, DF, ES, GO, MA, MT, MS, MG, PA, PB, PR, PE, PI, RJ, RN, RS, RO, RR, SC, SP, SE, TO

### Issue: "Memory error with large datasets"
**Solution**: Process in smaller batches
```bash
python main.py --states SP RJ BA  # One state at a time
```

### Issue: "Permission denied" saving files
**Solution**: Check folder permissions
```bash
# Linux/macOS
chmod -R 755 data/

# Windows - Run as Administrator or check folder properties
```

## Advanced Usage

### Using as a Library

```python
from data_fetcher import DataFetcher
from data_processor import DataProcessor
from visualizer import TowerVisualizer

# Fetch data
fetcher = DataFetcher()
df_raw = fetcher.fetch_all_towers(['SP', 'RJ'])

# Process data
processor = DataProcessor()
df_processed = processor.process_data(df_raw)

# Visualize
visualizer = TowerVisualizer()
visualizer.create_regional_maps(df_processed)
```

### Custom Analysis

```python
import pandas as pd

# Load processed data
df = pd.read_csv('data/processed/towers_all_*.csv')

# Find towers by operator
claro_towers = df[df['operator'] == 'Claro']
print(f"Claro towers: {len(claro_towers)}")

# Towers by region
region_counts = df.groupby('region').size()
print(region_counts)

# Export to Excel
df.to_excel('analysis.xlsx', index=False)
```

## Support & Documentation

- Full documentation: [Wiki](https://github.com/yourusername/novacorrente-towers/wiki)
- Issue tracker: [GitHub Issues](https://github.com/yourusername/novacorrente-towers/issues)
- API docs: See docstrings in source files

## Performance Tips

1. **First Run**: May take 2-5 minutes for all 27 states
2. **Subsequent Runs**: Process only updated states for faster execution
3. **Large Queries**: Use `--batch-size` to control memory usage
4. **Visualization**: Create maps for individual regions, not all at once

## Data Sources

- **ANATEL Mosaico**: https://sistemas.anatel.gov.br/
- **Dados Abertos**: https://dados.gov.br/
- **IBGE Geographic Data**: https://www.ibge.gov.br/

## Version Info

- Project: NovaCorrente Tower Location Report Generator
- Version: 1.0.0
- Last Updated: December 2024
- License: MIT

## Next Steps

1. ✅ Install and configure
2. ✅ Run first pipeline
3. ✅ Explore generated maps and reports
4. ✅ Customize for your specific needs
5. ✅ Schedule regular reports

Happy mapping! 🗺️
