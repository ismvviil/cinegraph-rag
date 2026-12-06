"""Explore the TMDB 5000 CSVs: load, parse the JSON columns, print simple stats.

Run from backend/:  python -m ingestion.explore_data
"""
import ast
import json
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
TOP_CAST = 8  # we only keep the first N cast members (they are the main actors)


def parse_names(raw: str) -> list[str]:
    """Turn a JSON string like '[{"id": 28, "name": "Action"}]' into ['Action']."""
    try:
        return [item["name"] for item in json.loads(raw)]
    except (TypeError, ValueError):
        return []


def parse_director(raw: str) -> str | None:
    """Find the director in the crew list (the entry whose job is 'Director')."""
    try:
        for member in json.loads(raw):
            if member.get("job") == "Director":
                return member["name"]
    except (TypeError, ValueError):
        pass
    return None


def load_movies() -> pd.DataFrame:
    """Load both CSVs, join them on movie id, and parse the JSON columns."""
    movies = pd.read_csv(DATA_DIR / "tmdb_5000_movies.csv")
    credits = pd.read_csv(DATA_DIR / "tmdb_5000_credits.csv")
    # The credits file calls the id column 'movie_id'; the title is duplicated there.
    credits = credits.rename(columns={"movie_id": "id"}).drop(columns=["title"])
    df = movies.merge(credits, on="id")

    df["genres"] = df["genres"].apply(parse_names)
    df["keywords"] = df["keywords"].apply(parse_names)
    df["cast"] = df["cast"].apply(lambda raw: parse_names(raw)[:TOP_CAST])
    df["director"] = df["crew"].apply(parse_director)
    df["year"] = pd.to_datetime(df["release_date"], errors="coerce").dt.year
    return df


def main() -> None:
    df = load_movies()
    print(f"Movies: {len(df)}")
    print(f"Missing overview: {df['overview'].isna().sum()}")
    print(f"Missing director: {df['director'].isna().sum()}")
    print(f"Missing year:     {df['year'].isna().sum()}")
    print(f"Year range: {int(df['year'].min())} - {int(df['year'].max())}")

    print("\nTop 10 genres:")
    print(df["genres"].explode().value_counts().head(10).to_string())
    print("\nTop 10 directors (by number of movies):")
    print(df["director"].value_counts().head(10).to_string())
    print("\nTop 10 actors (in the first cast slots):")
    print(df["cast"].explode().value_counts().head(10).to_string())

    sample = df[df["title"] == "Inception"].iloc[0]
    print("\nExample movie:")
    print(sample[["id", "title", "year", "genres", "director", "cast", "vote_average"]].to_string())


if __name__ == "__main__":
    main()
