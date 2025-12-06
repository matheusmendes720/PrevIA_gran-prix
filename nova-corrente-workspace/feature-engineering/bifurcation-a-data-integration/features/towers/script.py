
# Create comprehensive Python source code for the tower location project
# This will generate the main modules needed

source_code = {
    "requirements.txt": """# Core Data Processing
pandas==2.1.3
numpy==1.24.3
requests==2.31.0
beautifulsoup4==4.12.2

# Geospatial & Mapping
geopandas==0.13.2
folium==0.14.0
shapely==2.0.1
pyproj==3.6.0

# Visualization & Reporting
matplotlib==3.8.2
plotly==5.18.0
reportlab==4.0.7
openpyxl==3.11.2

# Web & API
httpx==0.25.1
lxml==4.9.3
scrapy==2.11.0

# Environment & Config
python-dotenv==1.0.0
pydantic==2.5.0

# Database & Storage
sqlite3  # Built-in
sqlalchemy==2.0.23

# Testing
pytest==7.4.3
pytest-cov==4.1.0
pytest-asyncio==0.21.1

# Development
black==23.12.0
flake8==6.1.0
isort==5.13.2
mypy==1.7.1

# Logging & Monitoring
python-json-logger==2.0.7

# API Testing
responses==0.24.1
""",
    
    "config.py": """\"\"\"
Configuration module for NovaCorrente Tower Location Report Generator
\"\"\"

import os
from pathlib import Path
from dotenv import load_dotenv
from typing import Dict, List

# Load environment variables
load_dotenv()

class Config:
    \"\"\"Base configuration\"\"\"
    
    # Project paths
    BASE_DIR = Path(__file__).resolve().parent
    DATA_DIR = BASE_DIR / 'data'
    RAW_DATA_DIR = DATA_DIR / 'raw'
    PROCESSED_DATA_DIR = DATA_DIR / 'processed'
    OUTPUT_DIR = DATA_DIR / 'outputs'
    
    # Create directories if they don't exist
    for dir_path in [RAW_DATA_DIR, PROCESSED_DATA_DIR, OUTPUT_DIR]:
        dir_path.mkdir(parents=True, exist_ok=True)
    
    # ANATEL Configuration
    ANATEL_API_BASE = "https://sistemas.anatel.gov.br/se/public/view/b/licenciamento.php"
    ANATEL_API_ENABLED = os.getenv('ANATEL_API_ENABLED', 'true').lower() == 'true'
    ANATEL_TIMEOUT = int(os.getenv('ANATEL_TIMEOUT', 30))
    
    # Web Scraping
    WEB_SCRAPING_ENABLED = os.getenv('WEB_SCRAPING_ENABLED', 'true').lower() == 'true'
    USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = BASE_DIR / 'logs' / 'app.log'
    LOG_FILE.parent.mkdir(exist_ok=True)
    
    # Data Processing
    BATCH_SIZE = int(os.getenv('BATCH_SIZE', 1000))
    VALIDATION_ENABLED = os.getenv('VALIDATION_ENABLED', 'true').lower() == 'true'
    
    # Output Formats
    OUTPUT_FORMATS = os.getenv('REPORT_FORMAT', 'csv,geojson,pdf,excel').split(',')
    
    # Brazilian States & Regions
    BRAZILIAN_REGIONS = {
        'North': ['AC', 'AP', 'AM', 'PA', 'RO', 'RR', 'TO'],
        'Northeast': ['AL', 'BA', 'CE', 'MA', 'PB', 'PE', 'PI', 'RN', 'SE'],
        'Midwest': ['DF', 'GO', 'MS', 'MT'],
        'Southeast': ['ES', 'MG', 'RJ', 'SP'],
        'South': ['PR', 'RS', 'SC']
    }
    
    STATE_NAMES = {
        'AC': 'Acre', 'AL': 'Alagoas', 'AP': 'Amapá', 'AM': 'Amazonas',
        'BA': 'Bahia', 'CE': 'Ceará', 'DF': 'Distrito Federal', 'ES': 'Espírito Santo',
        'GO': 'Goiás', 'MA': 'Maranhão', 'MT': 'Mato Grosso', 'MS': 'Mato Grosso do Sul',
        'MG': 'Minas Gerais', 'PA': 'Pará', 'PB': 'Paraíba', 'PR': 'Paraná',
        'PE': 'Pernambuco', 'PI': 'Piauí', 'RJ': 'Rio de Janeiro', 'RN': 'Rio Grande do Norte',
        'RS': 'Rio Grande do Sul', 'RO': 'Rondônia', 'RR': 'Roraima',
        'SC': 'Santa Catarina', 'SP': 'São Paulo', 'SE': 'Sergipe', 'TO': 'Tocantins'
    }
    
    # Coordinate bounds for Brazil
    BRAZIL_BOUNDS = {
        'min_lat': -33.75,
        'max_lat': 5.27,
        'min_lon': -73.99,
        'max_lon': -28.84
    }
    
    # API Rate Limiting
    RATE_LIMIT_REQUESTS = int(os.getenv('RATE_LIMIT_REQUESTS', 100))
    RATE_LIMIT_PERIOD = int(os.getenv('RATE_LIMIT_PERIOD', 60))  # seconds
    
    @classmethod
    def get_region_for_state(cls, state_code: str) -> str:
        \"\"\"Get region name for a given state code\"\"\"
        for region, states in cls.BRAZILIAN_REGIONS.items():
            if state_code in states:
                return region
        return 'Unknown'


class DevelopmentConfig(Config):
    \"\"\"Development configuration\"\"\"
    DEBUG = True
    LOG_LEVEL = 'DEBUG'
    BATCH_SIZE = 100


class ProductionConfig(Config):
    \"\"\"Production configuration\"\"\"
    DEBUG = False
    LOG_LEVEL = 'INFO'
    BATCH_SIZE = 5000


class TestingConfig(Config):
    \"\"\"Testing configuration\"\"\"
    DEBUG = True
    TESTING = True
    BATCH_SIZE = 50


# Select configuration based on environment
ENV = os.getenv('ENV', 'development').lower()
if ENV == 'production':
    config = ProductionConfig
elif ENV == 'testing':
    config = TestingConfig
else:
    config = DevelopmentConfig
""",
    
    "src/__init__.py": "\"\"\"NovaCorrente Tower Location Report Generator\"\"\"\\n__version__ = '1.0.0'",
}

# Save the files
for filename, content in source_code.items():
    filepath = f"/tmp/{filename}"
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✓ Created {filename}")

print("\n✅ Generated core configuration files!")
