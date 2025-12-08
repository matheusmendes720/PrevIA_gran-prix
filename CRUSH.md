# Nova Corrente - Demand Forecasting System

## Build/Test Commands

### Backend (Python)
```bash
# Install dependencies (CRITICAL: Use correct requirements file)
pip install -r backend/requirements_deployment.txt  # Production (NO ML - mandatory for deployment)
pip install -r backend/requirements_ml.txt         # ML processing only (offline)
pip install -r backend/requirements.txt           # Full dev (includes ML - local only)

# Type checking and linting
mypy backend/                                      # Type checking
ruff check backend/                                 # Linting
ruff format backend/                                # Auto-formatting
black backend/                                      # Alternative formatter

# Testing (CRITICAL: Single test command)
pytest backend/tests/test_basic.py                  # Run single test file
pytest backend/tests/ -k "test_name"               # Run specific test by name
pytest backend/tests/ -v                            # Verbose output
pytest backend/tests/ --cov=backend                 # With coverage

# API servers
python backend/run_server.py                         # Flask server
cd backend && uvicorn app.main:app --reload         # FastAPI server
python scripts/api_server.py                         # Alternative API

# Database migrations
alembic upgrade head                                # Apply migrations
alembic revision --autogenerate -m "message"        # Create migration
```

### Frontend (TypeScript/Next.js)
```bash
cd frontend
npm install                                         # Install deps
npm run dev                                        # Dev server (localhost:3001)
npm run build                                      # Production build
npm run start                                      # Production server
npm run lint                                       # ESLint
npm run lint:fix                                   # Auto-fix linting
npm run type-check                                 # TypeScript checking
npm run test                                       # Jest tests
npm run test:watch                                 # Jest watch mode
npm run test:coverage                              # With coverage
npm run validate:quick                             # Type-check + lint + test
npm run validate:full                              # Full validation
```

### ML/AI Pipeline
```bash
python scripts/train_models.py                      # Model training
python scripts/generate_forecast.py                # Generate predictions
python scripts/complete_ml_pipeline.py             # Full ML pipeline
python scripts/run_training_pipeline.py            # Alternative training
```

## Code Style Guidelines

### Python
- **Formatting**: Black (100 char line length) + Ruff
- **Imports**: Grouped (stdlib, third-party, local) with isort
- **Types**: Type hints required for all functions (PEP 484)
- **Naming**: snake_case for variables/functions, PascalCase for classes
- **Error Handling**: Specific exceptions, meaningful messages, proper logging
- **Docstrings**: Triple quotes for all modules, classes, and public functions
- **Security**: NO ML dependencies in deployment (requirements_deployment.txt only)
- **Database**: SQLAlchemy 2.0+ with async support, Alembic for migrations

### TypeScript/React
- **Style**: ESLint + Next.js config, strict TypeScript
- **Imports**: Named exports preferred, React imports at top
- **Types**: Strict mode enabled, avoid `any` types
- **Naming**: PascalCase for components, camelCase for variables/functions
- **Components**: Functional components with hooks only
- **File Structure**: Co-located components, styles, and tests
- **Testing**: Jest with React Testing Library

### ML/AI Architecture
- **Constraint**: ML processing offline-only, no ML deps in deployment
- **Models**: ARIMA, Prophet, LSTM for time series forecasting
- **Data**: Parquet format for processed data, PostgreSQL for serving
- **Validation**: Metrics in `backend/tests/`, backtesting required
- **Persistence**: Joblib for model storage, versioned by timestamp

## ByteRover MCP Integration (MANDATORY)
When working in this codebase:
- **MUST** use `byterover-store-knowledge` after learning patterns/fixing errors
- **MUST** use `byterover-retrieve-knowledge` before starting new tasks/debugging

## Key Dependencies
- **Backend**: FastAPI, SQLAlchemy, Pandas, Pydantic, Redis, PostgreSQL
- **Frontend**: Next.js 14, TypeScript, Tailwind CSS, Recharts, React-KaTeX
- **ML**: Prophet, ARIMA, LSTM (TensorFlow), scikit-learn (offline only)
- **Testing**: pytest (Python), Jest (TypeScript)
- **Infrastructure**: Docker, PostgreSQL 14+, Redis

## Project Constraints
- **ML Ops Constraint**: Zero ML dependencies in deployment container (ENFORCED)
- **Security**: JWT authentication, RBAC roles (ADMIN/ANALYST/VIEWER)
- **Performance**: Redis caching, PostgreSQL partitioning, materialized views
- **Validation**: Pre-commit hooks enforce ML constraints and code quality

## Common Patterns
- Use FastAPI dependency injection for services
- Database operations through SQLAlchemy models
- Error responses follow consistent JSON format
- Frontend API calls through centralized client
- ML models served via pre-computed results in PostgreSQL