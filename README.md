# CineGraph

A mobile chatbot that answers movie questions using **Graph RAG**: a knowledge graph (NetworkX) + a vector database (ChromaDB) + an LLM (gpt-oss via Groq).

> University project. Topic: movies. Data: TMDB 5000 Movies.

## Features
- Chat screen in a mobile app (React Native + Expo)
- Answers grounded only in retrieved data. If the data doesn't contain the answer, the bot says so.
- Each answer comes with the list of source movies used
- Handles graph questions, semantic questions, and hybrid ones

Planned extras: movie cards, example questions, conversation memory, movie detail screen, graph visualization, posters.

## Architecture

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
python -m ingestion.build_graph      # coming in milestone 3
python -m ingestion.build_vectors    # coming in milestone 4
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

## Screenshots
_To be added._

## Attribution
This product uses the TMDB dataset but is not endorsed or certified by TMDB.

## License
MIT. See [LICENSE](LICENSE).
