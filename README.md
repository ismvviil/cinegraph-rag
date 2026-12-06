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

Planned extras: movie cards, example questions, conversation memory, movie detail screen, graph visualization, posters.

## Architecture

![CineGraph architecture](docs/architecture.png)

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
