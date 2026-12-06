"""Explore the TMDB 5000 CSVs: load, parse the JSON columns, print simple stats.

Run from backend/:  python -m ingestion.explore_data
"""
from ingestion.data_loader import load_movies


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
