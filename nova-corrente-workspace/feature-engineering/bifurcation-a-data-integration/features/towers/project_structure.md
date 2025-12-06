# NovaCorrente Tower Location Report Generator

## Project Structure

```
novacorrente-towers/
├── requirements.txt
├── config.py
├── main.py
├── .env.example
├── README.md
├── data/
│   ├── raw/
│   ├── processed/
│   └── outputs/
├── src/
│   ├── __init__.py
│   ├── data_fetcher.py
│   ├── data_processor.py
│   ├── report_generator.py
│   └── visualizer.py
├── notebooks/
│   └── analysis.ipynb
└── tests/
    ├── __init__.py
    ├── test_fetcher.py
    └── test_processor.py
```

## Features

1. **Data Fetching**: Scrape tower coordinates from multiple sources
2. **Data Processing**: Clean, validate, and organize by state/region
3. **Report Generation**: Create detailed reports with statistics
4. **Visualization**: Generate interactive maps and charts
5. **Export Formats**: CSV, GeoJSON, Excel, PDF reports

## Installation & Usage

See README.md for detailed setup instructions.
