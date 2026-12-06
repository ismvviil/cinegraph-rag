"""Build the ChromaDB vector store: one document per movie.

Run from backend/:  python -m ingestion.build_vectors
The first run downloads Chroma's small default embedding model (~80 MB).
"""
import chromadb
import pandas as pd

from ingestion.data_loader import DATA_DIR, load_movies

CHROMA_DIR = DATA_DIR / "chroma_db"
COLLECTION = "movies"
BATCH = 500  # add documents in chunks so memory stays small


def make_document(row) -> str:
    """The text that gets embedded. Mixing title, genres, people and plot
    lets a search match on any of them ("Nolan", "heist", "dreams"...)."""
    year = "unknown year" if pd.isna(row.year) else int(row.year)
    overview = row.overview if isinstance(row.overview, str) else "No plot available."
    return (
        f"{row.title} ({year}). Genres: {', '.join(row.genres)}. "
        f"Director: {row.director if pd.notna(row.director) else 'unknown'}. "
        f"Starring: {', '.join(row.cast)}. Plot: {overview}"
    )


def make_metadata(row) -> dict:
    """Metadata stored next to the vector. movie_id links to the graph node
    'movie:{movie_id}'. Chroma metadata can't hold lists or None, so genres
    become a string and a missing year becomes 0."""
    return {
        "movie_id": int(row.id),
        "title": row.title,
        "year": 0 if pd.isna(row.year) else int(row.year),
        "genres": ", ".join(row.genres),
        "rating": float(row.vote_average),
    }


def main() -> None:
    df = load_movies()
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    # Delete and recreate so re-running the script never creates duplicates.
    if COLLECTION in [c.name for c in client.list_collections()]:
        client.delete_collection(COLLECTION)
    collection = client.create_collection(COLLECTION)

    rows = list(df.itertuples())
    for start in range(0, len(rows), BATCH):
        chunk = rows[start:start + BATCH]
        collection.add(
            ids=[str(r.id) for r in chunk],
            documents=[make_document(r) for r in chunk],
            metadatas=[make_metadata(r) for r in chunk],
        )
        print(f"Added {start + len(chunk)}/{len(rows)}")
    print(f"Done. Collection '{COLLECTION}' has {collection.count()} movies at {CHROMA_DIR}")


if __name__ == "__main__":
    main()
