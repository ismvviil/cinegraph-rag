# CineGraph: project notes for Claude

University project: a movie chatbot using Graph RAG (NetworkX graph + ChromaDB + Groq LLM), with a FastAPI backend and an Expo mobile app. Priority: simple, explainable code. The author must be able to present every part.

## Stack
Python 3.11+, pandas, NetworkX (pickle on disk), ChromaDB (persistent, default embeddings), Groq (`openai/gpt-oss-120b`), FastAPI, React Native + Expo.

## Structure
- `backend/app/`: `main.py` (routes), `config.py`, `llm.py`, `graph_store.py`, `vector_store.py`, `rag.py`
- `backend/ingestion/`: `data_loader.py`, `build_graph.py`, `build_vectors.py`, `explore_data.py`
- `backend/evaluation/`: 21 questions + `run_eval.py` (vector-only vs Graph RAG)
- `backend/tests/`, `docs/`
- `mobile/`: Expo app (`App.js` chat screen, `src/api.js`, `src/config.js`)
- `data/`: raw CSVs and generated stores (git-ignored)

`movie_id` links ChromaDB documents and graph nodes.

## Commands (run from `backend/` with the venv active)
- Install: `pip install -r requirements.txt`
- Ingest: `python -m ingestion.build_graph` then `python -m ingestion.build_vectors`
- API: `uvicorn app.main:app --host 0.0.0.0 --port 8000` (docs at /docs)
- Tests: `pytest`
- Evaluation: `python -m evaluation.run_eval` (uses the Groq key)
- App: `cd mobile && npx expo start`

## Code style
- Simple, readable Python with type hints and short docstrings
- Comments explain *why*, in plain English
- No unnecessary abstractions; no LangChain
- Each script runnable on its own

## Git rules
- Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`, `refactor:`, `test:`)
- Small commits, one logical change each
- One feature branch per milestone (`feat/ingestion`, `feat/rag-pipeline`, ...), merged into `main` when working

## Security rules
- The Groq key lives only in `backend/.env` (`GROQ_API_KEY`). Never print, log, commit or hardcode it.
- `.env` is git-ignored; `.env.example` has placeholders only.
- Never commit `data/` contents or `chroma_db/`.

## Working mode
Plan first, wait for approval, then work milestone by milestone. After each milestone, explain how to run it and summarize it in simple words.
