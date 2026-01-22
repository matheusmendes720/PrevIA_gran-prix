# Supabase Technical Synthesis (Phase 0/1)

## 1. Core Architecture

Supabase is an open-source Firebase alternative providing:

- **Database**: PostgreSQL (with Realtime support).
- **Authentication**: User management with JWT.
- **Storage**: Large file management.
- **Edge Functions**: Deno-based serverless functions.
- **Vector Store**: via the `pgvector` extension.

## 2. Python Integration (`supabase-py`)

### Initialization

```python
from supabase import create_client, Client

url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")
supabase: Client = create_client(url, key)
```

### Data Operations (PostgREST)

- **Insert**: `supabase.table("table_name").insert({"col": "val"}).execute()`
- **Select**: `supabase.table("table_name").select("*").eq("id", 1).execute()`
- **Update**: `supabase.table("table_name").update({"col": "new_val"}).match({"id": 1}).execute()`

## 3. Vector Services (`pgvector`)

### Schema Setup (SQL)

```sql
-- Enable vector extension
create extension if not exists vector;

-- Create table with vector column
create table items (
  id uuid primary key,
  content text,
  embedding vector(1536) -- Match your embedding model dimensions
);
```

### Semantic Search (RPC)

Supabase uses stored procedures for similarity search:

```python
response = supabase.rpc(
    "match_documents", 
    {
        "query_embedding": embedding,
        "match_threshold": 0.5,
        "match_count": 5
    }
).execute()
```

## 4. Gateway Extensibility

- **Realtime**: Listen to changes via `channel`:

  ```python
  supabase.channel('room1').on('postgres_changes', callback).subscribe()
  ```

- **Storage**: Manage buckets and objects:

  ```python
  supabase.storage.from_('bucket').upload(path, file)
  ```
