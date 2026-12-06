"""The Graph RAG pipeline: detect entities -> graph facts + vector hits -> LLM."""
from app.graph_store import GraphStore, get_graph_store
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


def answer_question(question: str) -> dict:
    """Run the full pipeline. Returns {"answer": str, "sources": [{movie_id, title, year}]}."""
    store = get_graph_store()
    entities = store.detect_entities(question)
    facts, graph_movies = graph_facts(store, entities)
    hits = search_movies(question, k=5)

    context = "GRAPH FACTS:\n" + ("\n".join(f"- {f}" for f in facts) if facts else "- (none found)")
    context += "\n\nSIMILAR MOVIES (text search):\n" + "\n".join(f"- {h['document']}" for h in hits)
    answer = ask_llm(SYSTEM_PROMPT, f"CONTEXT:\n{context}\n\nQUESTION: {question}")

    # Sources = movies that were in the context: graph ones first, then vector hits
    sources, seen = [], set()
    candidates = [(store.movie_id(m), store.info(m)["name"], store.info(m)["year"]) for m in graph_movies]
    candidates += [(h["movie_id"], h["title"], h["year"] or None) for h in hits]
    for movie_id, title, year in candidates:
        if movie_id not in seen and len(sources) < MAX_SOURCES:
            seen.add(movie_id)
            sources.append({"movie_id": movie_id, "title": title, "year": year})
    return {"answer": answer, "sources": sources}


if __name__ == "__main__":
    # Manual test:  python -m app.rag "Which movies did Christopher Nolan direct?"
    import sys

    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252

    result = answer_question(" ".join(sys.argv[1:]))
    print(result["answer"])
    print("\nSources:", ", ".join(f"{s['title']} ({s['year']})" for s in result["sources"]))
