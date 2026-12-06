"""Query the ChromaDB movie collection."""
import chromadb

from ingestion.build_vectors import CHROMA_DIR, COLLECTION

_collection = None


def _get_collection():
    """Open the collection once and reuse it."""
    global _collection
    if _collection is None:
        client = chromadb.PersistentClient(path=str(CHROMA_DIR))
        _collection = client.get_collection(COLLECTION)
    return _collection


def search_movies(query: str, k: int = 5) -> list[dict]:
    """Return the k movies whose text is most similar to the query."""
    result = _get_collection().query(query_texts=[query], n_results=k)
    return [
        {**meta, "document": doc, "distance": dist}
        for meta, doc, dist in zip(
            result["metadatas"][0], result["documents"][0], result["distances"][0]
        )
    ]


if __name__ == "__main__":
    # Quick manual check:  python -m app.vector_store "dreams and memory"
    import sys

    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252

    for hit in search_movies(" ".join(sys.argv[1:]) or "dreams and memory"):
        print(f"{hit['title']} ({hit['year']}) rating={hit['rating']} dist={hit['distance']:.3f}")
