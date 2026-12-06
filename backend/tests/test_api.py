"""API tests. The RAG pipeline is replaced by a fake so no LLM call (or quota) is used."""
from fastapi.testclient import TestClient

from app import main
from app.llm import LLMError

client = TestClient(main.app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_chat_returns_answer_and_sources(monkeypatch):
    fake = {"answer": "Nolan directed Inception.",
            "sources": [{"movie_id": 27205, "title": "Inception", "year": 2010,
                         "rating": 8.1, "genres": ["Action"]}]}
    monkeypatch.setattr(main, "answer_question", lambda q: fake)
    response = client.post("/chat", json={"question": "Who directed Inception?"})
    assert response.status_code == 200
    assert response.json() == fake


def test_empty_question_rejected():
    assert client.post("/chat", json={"question": ""}).status_code == 422
    assert client.post("/chat", json={"question": "   "}).status_code == 422


def test_llm_failure_gives_502(monkeypatch):
    def broken(question):
        raise LLMError("LLM request failed")
    monkeypatch.setattr(main, "answer_question", broken)
    response = client.post("/chat", json={"question": "hi"})
    assert response.status_code == 502
    assert "LLM request failed" in response.json()["detail"]
