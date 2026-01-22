# Minimal Dockerfile for Railway/Render Free Tier
FROM python:3.11-slim

WORKDIR /app

# Copy requirements
COPY requirements-langbase.txt .
RUN pip install --no-cache-dir -r requirements-langbase.txt

# Copy application
COPY lib/ ./lib/
COPY api/ ./api/
COPY .env .env

# Expose port
EXPOSE 8000

# Run with uvicorn
CMD ["uvicorn", "api.agent_endpoint:app", "--host", "0.0.0.0", "--port", "8000"]
