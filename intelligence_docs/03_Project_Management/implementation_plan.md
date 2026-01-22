# Supabase FastAPI Gateway Implementation Plan

## Goal

Create a production-grade FastAPI gateway that orchestrates Langbase Expert Agents and provides extensible data/vector services via Supabase.

## User Review Required
>
> [!IMPORTANT]
> This gateway requires `SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY` to be set in the `.env` file for full vector service functionality.

## Proposed Changes

### [NEW] API Gateway Component

#### [NEW] [supabase_gateway.py](file:///c:/Users/mathe/code_space/PrevIA_gran-prix/api/supabase_gateway.py)

A robust FastAPI server featuring:

- **Expert Routing**: Delegates queries to Langbase Expert Agents.
- **Vector Search**: Integrating `pgvector` for semantic document retrieval.
- **Data Persistence**: Automatic logging of agent interactions to Supabase.
- **Extensible Schema**: Support for further data services (Realtime, Storage).

#### [NEW] [requirements-gateway.txt](file:///c:/Users/mathe/code_space/PrevIA_gran-prix/requirements-gateway.txt)

Dependencies for the gateway:

- `supabase`
- `fastapi`
- `uvicorn`
- `langbase`
- `pydantic-settings`

### Environment Configuration

#### [MODIFY] [.env](file:///c:/Users/mathe/code_space/PrevIA_gran-prix/.env)

Add the following placeholders:

- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`
- `SUPABASE_DEFAULT_BUCKET`

## Verification Plan

### Automated Tests

- **Endpoint Test**: `uvicorn api.supabase_gateway:app --port 8080`
- **Health Check**: Verify `/health` returns Supabase connection status.
- **Integration Test**: Send a query that requires vector lookup and verify the joint Langbase + Supabase response.

### Manual Verification

- Verify that interactions are correctly logged in the Supabase Dashboard.
- Test vector upsert and search via dedicated API routes.
