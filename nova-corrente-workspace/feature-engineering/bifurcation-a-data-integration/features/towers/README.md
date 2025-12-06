# NovaCorrente Tower Location Report Generator

A comprehensive Python application to scrape, process, and visualize NovaCorrente tower locations across Brazil, organized by state and region.

## Features

- ✅ Multi-source data fetching (ANATEL, public APIs, web scraping)
- ✅ Automated data cleaning and validation
- ✅ Geographic organization by state (UF) and region
- ✅ Interactive maps with Folium
- ✅ Detailed statistical reports
- ✅ Multiple export formats (CSV, GeoJSON, Excel, PDF)
- ✅ Docker support for easy deployment
- ✅ Unit tests and data validation

## Quick Start

### Prerequisites

- Python 3.8+
- Git
- Docker (optional)

### Installation

```bash
# Clone repository
git clone https://github.com/yourusername/novacorrente-towers.git
cd novacorrente-towers

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env
```

### Configuration

Edit `.env` file with your settings:

```env
# Data Sources
ANATEL_API_ENABLED=true
WEB_SCRAPING_ENABLED=true
GEOJSON_SOURCE_URL=https://raw.githubusercontent.com/datasets/geo-countries/master/data/countries.geojson

# Output Settings
OUTPUT_DIR=./data/outputs
REPORT_FORMAT=pdf,csv,geojson,excel

# Logging
LOG_LEVEL=INFO

# API Credentials (if needed)
API_KEY=your_api_key_here
```

### Usage

```bash
# Run full pipeline
python main.py

# Run specific mode
python main.py --mode fetch      # Only fetch data
python main.py --mode process    # Only process data
python main.py --mode generate   # Only generate reports
python main.py --mode visualize  # Only create visualizations

# Generate specific report format
python main.py --format pdf,csv
```

## Data Sources

1. **ANATEL Mosaico System** - Official Brazilian telecommunications tower registry
   - API: `https://sistemas.anatel.gov.br/`
   - Format: JSON/CSV
   - Frequency: Updated daily
   - Contains: ~100,000+ licensed radio base stations

2. **Dados Abertos ANATEL** - Open government data portal
   - URL: `https://dados.gov.br/`
   - Format: CSV, GeoJSON, Parquet
   - Licensed under Creative Commons

3. **GeoJSON Brazil Maps** - Geographic boundaries and coordinates
   - Source: IBGE (Brazilian Institute of Geography and Statistics)
   - Format: GeoJSON
   - Includes: State boundaries, municipalities, regions

## Output Formats

### CSV Report
```
tower_id,latitude,longitude,state_code,state_name,region,municipality,operator,maintenance_hours,last_update
NC00001,-12.9689,-38.5106,BA,Bahia,Northeast,Salvador,Claro,24,2024-12-05
NC00002,-22.9068,-43.1729,RJ,Rio de Janeiro,Southeast,Rio de Janeiro,Vivo,24,2024-12-05
```

### GeoJSON Format
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "properties": {
        "tower_id": "NC00001",
        "state": "Bahia",
        "region": "Northeast",
        "operator": "Claro"
      },
      "geometry": {
        "type": "Point",
        "coordinates": [-38.5106, -12.9689]
      }
    }
  ]
}
```

### PDF Report
- Summary statistics by state/region
- Distribution charts
- Regional maps
- Operator breakdown
- Data quality metrics

## API Documentation

### Main Module

```python
from src.data_fetcher import fetch_towers
from src.data_processor import process_tower_data
from src.report_generator import generate_report
from src.visualizer import create_map

# Fetch data
towers_data = fetch_towers(
    source='anatel',
    state='BA'
)

# Process data
processed = process_tower_data(towers_data)

# Generate report
report = generate_report(
    data=processed,
    format='pdf',
    output_path='./data/outputs'
)

# Create visualization
map_obj = create_map(
    data=processed,
    center=[-10, -55],
    zoom=4
)
```

## Brazilian States & Regions

### Regions

- **North** (7 states): AC, AP, AM, PA, RO, RR, TO
- **Northeast** (9 states): AL, BA, CE, MA, PB, PE, PI, RN, SE
- **Midwest** (4 states): DF, GO, MS, MT
- **Southeast** (4 states): ES, MG, RJ, SP
- **South** (3 states): PR, RS, SC

### State Codes (UF - Unidade Federativa)

```
AC - Acre
AL - Alagoas
AP - Amapá
AM - Amazonas
BA - Bahia
CE - Ceará
DF - Distrito Federal
ES - Espírito Santo
GO - Goiás
MA - Maranhão
MT - Mato Grosso
MS - Mato Grosso do Sul
MG - Minas Gerais
PA - Pará
PB - Paraíba
PR - Paraná
PE - Pernambuco
PI - Piauí
RJ - Rio de Janeiro
RN - Rio Grande do Norte
RS - Rio Grande do Sul
RO - Rondônia
RR - Roraima
SC - Santa Catarina
SP - São Paulo
SE - Sergipe
TO - Tocantins
```

## Dependencies

See `requirements.txt` for complete list:

- pandas - Data manipulation
- requests - HTTP client
- beautifulsoup4 - Web scraping
- folium - Interactive maps
- matplotlib - Static visualizations
- reportlab - PDF generation
- geopandas - Geospatial analysis
- openpyxl - Excel generation

## Docker Deployment

```bash
# Build image
docker build -t novacorrente-towers:latest .

# Run container
docker run -v $(pwd)/data:/app/data \
           -v $(pwd)/.env:/app/.env \
           novacorrente-towers:latest

# Run with specific parameters
docker run -e MODE=fetch -e STATE=SP novacorrente-towers:latest
```

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test
pytest tests/test_fetcher.py -v
```

## Performance Metrics

- Data fetching: ~5-10 seconds per state
- Processing: ~2-3 seconds for 1,000 towers
- PDF generation: ~30-60 seconds per report
- Map generation: ~10-15 seconds per region

## Troubleshooting

### Issue: "No towers found for state"
- Check if state code is correct (use UF format: BA, SP, RJ, etc.)
- Verify API endpoints are accessible
- Check internet connection

### Issue: "Coordinates out of bounds"
- Data validation failed - check raw data files
- Ensure latitude range: -33 to 5
- Ensure longitude range: -74 to -28

### Issue: "Memory error with large datasets"
- Process data in chunks: `process_by_chunk(data, chunk_size=1000)`
- Use database backend instead of in-memory processing

## Contributing

1. Fork repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## License

MIT License - See LICENSE file for details

## Support

- Documentation: [Wiki](https://github.com/yourusername/novacorrente-towers/wiki)
- Issues: [GitHub Issues](https://github.com/yourusername/novacorrente-towers/issues)
- Discussions: [GitHub Discussions](https://github.com/yourusername/novacorrente-towers/discussions)

## References

- ANATEL Official: https://www.gov.br/anatel/
- Dados Abertos: https://dados.gov.br/
- IBGE Geographic Data: https://www.ibge.gov.br/
- Brazilian Geospatial Standards: https://www.concar.gov.br/

## Author

Your Name - [@yourtwitter](https://twitter.com/yourtwitter)

## Changelog

### v1.0.0 (2024-12-05)
- Initial release
- Multi-source data fetching
- Complete data processing pipeline
- Report generation (PDF, CSV, GeoJSON, Excel)
- Interactive map visualization
- Docker support
- Comprehensive test suite
