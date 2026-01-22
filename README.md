# Nova Corrente Intelligence Agent

AI-powered strategic advisor for supply chain and telecom operations.

## Quick Start

```bash
# Install dependencies
pip install -r requirements-langbase.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys

# Run locally
uvicorn api.agent_endpoint:app --reload
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/ask` | POST | Ask the agent |
| `/health` | GET | Detailed health |
| `/cache/stats` | GET | Cache statistics |

## Deploy to Railway (Free Tier)

```bash
# Install Railway CLI
npm install -g railway

# Login and deploy
railway login
railway up
```

## Environment Variables

- `LANGBASE_API_KEY` - Langbase API key
- `LLM_API_KEY` - OpenAI API key

## License

MIT
