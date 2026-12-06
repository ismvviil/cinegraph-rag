"""FastAPI app: the REST API the mobile app talks to.

Run from backend/:  uvicorn app.main:app --reload --host 0.0.0.0
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.graph_store import get_graph_store
from app.llm import LLMError
from app.rag import answer_question
from app.vector_store import search_movies


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load the graph and the embedding model at start-up, so the first
    question is not slow."""
    get_graph_store()
    search_movies("warm up", k=1)
    yield


app = FastAPI(title="CineGraph API", lifespan=lifespan)

# The Expo app runs on another origin (phone / browser), so allow cross-origin calls.
# Fine for a student project; restrict the origins for a real deployment.
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)


class Source(BaseModel):
    movie_id: int
    title: str
    year: int | None = None
    rating: float | None = None
    genres: list[str] = []


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]


@app.get("/health")
def health() -> dict:
    """Used by the app (and by you) to check the server is up."""
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> dict:
    """Answer a movie question with Graph RAG."""
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="Question must not be empty")
    try:
        return answer_question(question)
    except LLMError as exc:
        # 502 = our server is fine but the service behind it (Groq) failed
        raise HTTPException(status_code=502, detail=str(exc))
