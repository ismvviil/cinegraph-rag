# CineGraph

A mobile chatbot that answers movie questions using **Graph RAG**: a knowledge graph (NetworkX) + a vector database (ChromaDB) + an LLM (gpt-oss via Groq).

> University project. Topic: movies. Data: TMDB 5000 Movies.
>
> Project report (7 pages, with the 2-minute speech): [docs/report/CineGraph_Report.pdf](docs/report/CineGraph_Report.pdf)

## Features
- Chat screen in a mobile app (React Native + Expo)
- Answers grounded only in retrieved data. If the data doesn't contain the answer, the bot says so.
- Each answer comes with the list of source movies used
- Handles graph questions, semantic questions, and hybrid ones
- Evaluated two ways against a vector-only baseline: keyword scoring on 21 questions, and
  RAGAS (faithfulness, answer relevancy, context precision, context recall)

Planned extras: movie cards, example questions, conversation memory, movie detail screen, graph visualization, posters.

## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/architecture-dark.svg">
  <img alt="Animated CineGraph architecture: mobile app, FastAPI, Graph RAG pipeline, NetworkX graph, ChromaDB, Groq LLM" src="docs/diagrams/architecture-light.svg" width="100%">
</picture>

This animated diagram walks through the offline data preparation, then one question end to end. It was made with Archify from the real code; its sources are in [docs/diagrams/source](docs/diagrams/source). Static version: [docs/architecture.png](docs/architecture.png).

Same flow as text (GitHub draws this one):

```mermaid
flowchart TD
    subgraph Offline["Offline ingestion (run once)"]
        CSV[TMDB CSVs] --> P[pandas cleaning]
        P --> G[(NetworkX graph<br/>Movie / Person / Genre)]
        P --> V[(ChromaDB<br/>one document per movie)]
    end
    subgraph Online["Online: answering a question"]
        U[Mobile app] -->|POST /chat| API[FastAPI]
        API --> E[Detect entities in question]
        E --> GR[Graph retrieval]
        API --> VR[Vector retrieval top-k]
        G --> GR
        V --> VR
        GR --> M[Merge contexts]
        VR --> M
        M --> L[Groq LLM]
        L -->|answer + sources| U
    end
```

`movie_id` is the link between the graph and ChromaDB.

## Tech stack
| Part | Tool |
|---|---|
| Language | Python 3.11+ |
| Data | TMDB 5000 Movies (Kaggle) + pandas |
| Vector DB | ChromaDB (persistent) |
| Graph | NetworkX (saved to disk) |
| LLM | Groq API, `openai/gpt-oss-120b` |
| Backend | FastAPI |
| Mobile | React Native + Expo (Expo Go) |

## Setup

### Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env      # then put your Groq key in backend/.env
```
Get a free key at https://console.groq.com. Never commit `.env`.

### Data
Download `tmdb_5000_movies.csv` and `tmdb_5000_credits.csv` from
https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata and put them in `data/`.
They are git-ignored.

### Build the stores (run once)
```bash
python -m ingestion.build_graph      # ~1 min, writes data/movie_graph.pkl
python -m ingestion.build_vectors    # ~2 min, writes data/chroma_db/
```

### Run the API
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000   # then open http://localhost:8000/docs
```

### Mobile app
Needs Node.js and the **Expo Go** app on your phone. Phone and PC must be on the same Wi-Fi.
```bash
cd mobile
npm install
npx expo start                       # scan the QR code with Expo Go
```
Start the backend first (see above). The app finds the PC's address from Expo
automatically; if it can't, set `MANUAL_API_URL` in `mobile/src/config.js`.

### Tests
```bash
cd backend && pytest
```

## Example questions
- Which movies did Christopher Nolan direct? (graph)
- Which actors played in both a Nolan and a Tarantino movie? (multi-hop graph)
- Recommend a movie about dreams and memory. (vector)
- Sci-fi movies similar to Interstellar with the same actor? (hybrid)

## Evaluation: vector-only RAG vs Graph RAG
21 questions with automatic scoring, same LLM for both systems
(details and every question in [docs/evaluation.md](docs/evaluation.md)).

| Category | Questions | Vector-only | Graph RAG |
|---|---|---|---|
| Graph (who directed / played in what) | 6 | 67% | 100% |
| Multi-hop (actors linked to two directors) | 3 | 0% | 100% |
| Vector (themes, recommendations) | 5 | 60% | 80% |
| Hybrid (graph + meaning) | 4 | 75% | 100% |
| Refusal (data can't answer) | 3 | 100% | 100% |
| **All** | 21 | **62%** | **95%** |

Run it yourself (about 42 LLM calls): `cd backend && python -m evaluation.run_eval`

How to read this: vector search finds *similar text*, so it misses complete lists
(only half of Nolan's movies) and cannot follow links such as "actor in a Nolan movie AND
a Tarantino movie". The graph gives exact facts. Both systems refuse questions the data
can't answer.

## RAGAS evaluation
We also score both systems with [RAGAS](https://docs.ragas.io), the standard RAG evaluation
framework, on its 4 core metrics (0 to 1, higher is better). Full tables:
[docs/ragas_evaluation.md](docs/ragas_evaluation.md), per question: [docs/ragas_scores.csv](docs/ragas_scores.csv).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/ragas-evaluation-dark.svg">
  <img alt="Animated RAGAS evaluation pipeline: test questions, vector-only RAG and Graph RAG, RAGAS samples, Gemini judge, report" src="docs/diagrams/ragas-evaluation-light.svg" width="100%">
</picture>

| Metric | What it checks | Vector-only | Graph RAG |
|---|---|---|---|
| Faithfulness | Every claim in the answer is supported by the retrieved context (no hallucination) | 0.88 | 0.89 |
| Answer relevancy | The answer addresses the question | 0.53 | **0.71** |
| Context precision | The useful contexts are ranked at the top of what was retrieved | 0.15 | **0.59** |
| Context recall | The retrieved context contains everything needed for the correct answer | 0.06 | **0.81** |

Setup: 10 questions (2 per category), each answered by both systems. RAGAS compares every
answer and its retrieved context with a hand-written reference answer
(`backend/evaluation/questions.py`). The judge LLM is Google Gemini (`gemini-2.5-flash`),
a different model from the chatbot's, so the bot does not grade itself. Embeddings are the
same local MiniLM model as ChromaDB.

How to read this:
- **Context recall is the big difference (0.06 vs 0.81).** For graph, multi-hop and hybrid
  questions, vector search almost never retrieves the facts needed (e.g. *all* of Nolan's
  movies, or an actor linked to two directors). The knowledge graph does.
- **Context precision** is higher for Graph RAG because the exact graph facts come first in
  the context.
- **Faithfulness is high for both**: the prompt tells the LLM to use only the context, so
  neither system invents much. The difference is that Graph RAG *has* the right context.
- On pure theme questions (Vector category) both systems use the same ChromaDB search and
  score about the same, as expected.

Choices and limits:
- **Sample of 10 questions** instead of 21: RAGAS makes many judge calls (about 16,000
  tokens per answer) and free API tiers limit them per day. The keyword evaluation above
  still covers all 21 questions.
- **Refusal questions are left out of the overall scores**: RAGAS gives 0 by design to an
  answer like "I don't have that information" (answer relevancy treats it as evasive), so
  it cannot reward a correct refusal. The keyword evaluation checks refusals (both 100%).
- With only 2 questions per category, a single answer moves a category score a lot.
  The judge is an LLM too, so scores can change slightly between runs.

Run it yourself (needs a free Gemini key in `backend/.env` as `GEMINI_API_KEY`):
```bash
cd backend
pip install -r requirements-eval.txt   # RAGAS (kept apart: it pulls in LangChain)
python -m evaluation.run_ragas         # --all for 21 questions, --fresh to re-ask the chatbot
```
The chatbot's answers and every judge call are cached in `data/`, so a re-run after a
rate-limit error continues where it stopped.

## Screenshots
| Home | Graph | Multi-hop | Vector | No data |
|---|---|---|---|---|
| <img src="docs/app-1-home-examples.jpeg" width="170"> | <img src="docs/app-2-graph-nolan-movies.jpeg" width="170"> | <img src="docs/app-3-multihop-nolan-tarantino.jpeg" width="170"> | <img src="docs/app-4-vector-dreams-memory.jpeg" width="170"> | <img src="docs/app-5-refusal-no-data.jpeg" width="170"> |

## Known limitations
- The data has only movies (TMDB 5000, 1916 to 2017), no TV series and nothing recent.
- Only the 8 top-billed actors per movie are in the graph.
- The default ChromaDB embedding model is small. "Dreams and memory" does not surface
  *Inception*, and the bot then says it has no single matching movie.
- A last name alone (e.g. "Nolan") is understood only when it clearly belongs to one person.
- Questions are answered one at a time, with no conversation memory yet.

## Attribution
This product uses the TMDB dataset but is not endorsed or certified by TMDB.

## License
MIT. See [LICENSE](LICENSE).
