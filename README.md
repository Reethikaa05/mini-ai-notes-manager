# Mini AI-Powered Notes Manager

A small notes web app with local AI-powered semantic search using sentence-transformers embeddings.

## What you get
- FastAPI backend (Python)
- SQLite database (local file)
- sentence-transformers embedding model (local) saved per note
- React frontend (simple, clean) with add/search/list features

## Quick setup (backend)
1. Create & activate a Python venv.

```bash
python -m venv venv
source venv/bin/activate   # mac/linux
venv\Scripts\activate     # windows
```

2. Install backend dependencies

```bash
cd backend
pip install -r requirements.txt
```

3. Run backend

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000.0.1 --port 8000

```

The API will run at `http://127.0.0.1:8000`.

## Quick setup (frontend)
1. Open a new terminal and go to `frontend`.

```bash
cd frontend
npm install
npm start
```

The React app will run at `http://localhost:3000` and talk to the backend at `http://127.0.0.1:8000`.

## Notes
- The project uses `sentence-transformers` (all-MiniLM-L6-v2) — small & fast for local use.
- Embeddings are stored as JSON text in the database for portability.
- See `notes.md` for design rationale and trade-offs.


## Extras added
- Dockerfiles and docker-compose to run backend + frontend.
- JWT authentication (register and token endpoints).
- Tags support (comma-separated tags on notes).
- Pytest tests for basic flows (register, login, create note, search).

## Running with Docker Compose
1. Copy `.env.sample` to `.env` and set SECRET_KEY
2. docker-compose up --build

## Notes
- For tests: run `pytest backend/tests` (ensure dependencies installed)
