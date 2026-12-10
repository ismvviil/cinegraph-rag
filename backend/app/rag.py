"""The Graph RAG pipeline: detect entities -> graph facts + vector hits -> LLM."""
from app.graph_store import GraphStore, get_graph_store, normalize
from app.llm import ask_llm
from app.vector_store import search_movies

MAX_SOURCES = 10
MAX_LIST = 15  # longest movie list we put in the prompt (keeps it small and cheap)

SYSTEM_PROMPT = """You are CineGraph, a movie assistant.
Answer ONLY with the information in the CONTEXT below.
- GRAPH FACTS are exact and reliable (who directed / acted in what).
- SIMILAR MOVIES come from a text search; they are only loosely related, so use them
  for recommendations or themes, never as proof that someone directed or acted in a movie.
- If the context does not contain the answer, say clearly that you don't have that
  information in your movie data. Do not use outside knowledge and do not guess.
- Be concise and friendly. Mention movie titles with their year."""


# Baseline for the evaluation: a plain RAG prompt that knows nothing about the graph.
VECTOR_ONLY_PROMPT = """You are CineGraph, a movie assistant.
Answer ONLY with the information in the CONTEXT below.
If the context does not contain the answer, say clearly that you don't have that
information in your movie data. Do not use outside knowledge and do not guess.
Be concise. Mention movie titles with their year."""


def graph_facts(store: GraphStore, entities: list[str]) -> tuple[list[str], list[str]]:
    """Turn the detected entities into plain-text facts.
    Returns (fact lines, movie nodes mentioned in the facts, most important first)."""
    movies = [e for e in entities if e.startswith("movie:")]
    people = [e for e in entities if e.startswith("person:")]
    genres = [e for e in entities if e.startswith("genre:")]
    genre = genres[0] if genres else None
    lines: list[str] = []
    mentioned: list[str] = []

    for m in movies:
        d = store.movie_details(m)
        info = store.info(m)
        lines.append(f"{store.movie_label(m)}: rating {info['rating']}, genres {', '.join(d['genres'])}, "
                     f"director {d['director'] or 'unknown'}, cast {', '.join(d['cast'])}.")
        mentioned.append(m)

    for p in people:
        pairs = store.person_movies(p)
        if genre:
            pairs = [x for x in pairs if store.movies_with_genre(x[0], genre)]
        shown = pairs[:MAX_LIST]
        listing = "; ".join(f"{store.movie_label(m)} [{role}]" for m, role in shown)
        lines.append(f"{store.info(p)['name']} has {len(pairs)} movies in the data"
                     f"{' of this genre' if genre else ''}: {listing or 'none'}.")
        mentioned += [m for m, _ in shown]

    # Two or more people: shared movies, and people who worked with both (multi-hop)
    for i, a in enumerate(people):
        for b in people[i + 1:]:
            na, nb = store.info(a)["name"], store.info(b)["name"]
            shared = store.shared_movies(a, b)
            lines.append(f"Movies with both {na} and {nb}: "
                         f"{'; '.join(store.movie_label(m) for m in shared) or 'none'}.")
            mentioned += shared
            for person, with_a, with_b in store.common_connections(a, b)[:MAX_LIST]:
                lines.append(
                    f"{store.info(person)['name']} worked with both: "
                    f"{', '.join(store.movie_label(m) for m in sorted(with_a))} (with {na}) and "
                    f"{', '.join(store.movie_label(m) for m in sorted(with_b))} (with {nb}).")
            if not store.common_connections(a, b):
                lines.append(f"Nobody in the data worked with both {na} and {nb}.")

    # A movie: other movies with the same actors (filtered by genre if one was named)
    genre_name = f"{store.info(genre)['name']} " if genre else ""
    for m in movies:
        for person, others in list(store.same_cast_movies(m, genre).items())[:5]:
            shown = others[:5]
            lines.append(f"{genre_name}movies that share the actor {store.info(person)['name']} "
                         f"with {store.info(m)['name']}: {'; '.join(store.movie_label(x) for x in shown)}.")
            mentioned += shown
    return lines, mentioned


def pick_sources(store: GraphStore, answer: str, graph_movies: list[str], hits: list[dict]) -> list[dict]:
    """Sources = movies from the context that the answer actually mentions, in the
    order they appear. So a refusal ("I don't have that data") has no sources, and
    extra movies the LLM did not use are not listed."""
    candidates = []
    for m in graph_movies:
        candidates.append({"movie_id": store.movie_id(m), "title": store.info(m)["name"],
                           "year": store.info(m)["year"], "rating": store.info(m)["rating"],
                           "genres": store.movie_details(m)["genres"]})
    for h in hits:
        candidates.append({"movie_id": h["movie_id"], "title": h["title"], "year": h["year"] or None,
                           "rating": h["rating"], "genres": h["genres"].split(", ")})

    text = f" {normalize(answer)} "
    found, seen = [], set()
    for c in candidates:
        title = normalize(c["title"])
        position = text.find(f" {title} ") if title else -1
        if position >= 0 and c["movie_id"] not in seen:
            seen.add(c["movie_id"])
            found.append((position, c))
    found.sort(key=lambda item: item[0])
    return [c for _, c in found[:MAX_SOURCES]]


def answer_question(question: str, use_graph: bool = True) -> dict:
    """Run the full pipeline. Returns {"answer": str, "sources": [{movie_id, title, year, ...}],
    "contexts": [str]}.

    "contexts" is every retrieved piece of text the LLM saw (graph facts first, then
    ChromaDB documents). The API does not send it to the app; the RAGAS evaluation uses it.
    use_graph=False gives the vector-only baseline used in the evaluation.
    """
    store = get_graph_store()
    if use_graph:
        facts, graph_movies = graph_facts(store, store.detect_entities(question))
        hits = search_movies(question, k=5)
        graph_part = "\n".join(f"- {f}" for f in facts) if facts else "- (none found)"
        vector_part = "\n".join(f"- {h['document']}" for h in hits)
        context = f"GRAPH FACTS:\n{graph_part}\n\nSIMILAR MOVIES (text search):\n{vector_part}"
        prompt = SYSTEM_PROMPT
    else:
        facts, graph_movies = [], []
        hits = search_movies(question, k=10)  # more hits than Graph RAG, to be generous to the baseline
        vector_part = "\n".join(f"- {h['document']}" for h in hits)
        context = f"MOVIES (text search):\n{vector_part}"
        prompt = VECTOR_ONLY_PROMPT
    answer = ask_llm(prompt, f"CONTEXT:\n{context}\n\nQUESTION: {question}")

    sources = pick_sources(store, answer, graph_movies, hits)
    contexts = facts + [h["document"] for h in hits]
    return {"answer": answer, "sources": sources, "contexts": contexts}


if __name__ == "__main__":
    # Manual test:  python -m app.rag "Which movies did Christopher Nolan direct?"
    import sys

    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252

    result = answer_question(" ".join(sys.argv[1:]))
    print(result["answer"])
    print("\nSources:", ", ".join(f"{s['title']} ({s['year']}, {s['rating']})" for s in result["sources"]))
