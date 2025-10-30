# Notes (design & rationale)

## Backend design
- Framework: **FastAPI** — chosen for quick API creation, automatic docs (Swagger), async support, and developer ergonomics.
- Endpoints: POST /notes, GET /notes, POST /search.
- Embeddings: computed using sentence-transformers (local). Stored as JSON string in `embedding` column.

## Database schema
- Table: `notes` with columns:
  - id (integer PK)
  - title (text, not null)
  - content (text, not null)
  - embedding (text) — JSON array
  - created_at (timestamp)

Trade-offs: using SQLite for simplicity (file-based). For scale, use PostgreSQL + vector index (pgvector) or a dedicated vector DB.

## AI Search logic
- Use `all-MiniLM-L6-v2` model to compute 384-d embeddings.
- For search: compute query embedding, load embeddings for candidate notes from DB, compute cosine similarity (numpy), and return top-K.
- For larger datasets, store embeddings in a vector-aware DB (pgvector, Milvus, Weaviate) and use index (HNSW).

## Improvements 
- Add JWT auth and per-user notes.
- Add tags and clustering (k-means over embeddings).
- Use pgvector for indexing and fast approximate nearest neighbors.
