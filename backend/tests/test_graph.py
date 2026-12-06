"""Tests for the graph builder, using a tiny in-memory dataframe (no CSV needed)."""
import pandas as pd

from ingestion.build_graph import build_graph, movie_key


def tiny_df() -> pd.DataFrame:
    return pd.DataFrame([
        dict(id=1, title="Inception", year=2010, vote_average=8.1,
             genres=["Action", "Science Fiction"], director="Christopher Nolan",
             cast=["Leonardo DiCaprio", "Elliot Page"]),
        dict(id=2, title="Interstellar", year=2014, vote_average=8.0,
             genres=["Science Fiction"], director="Christopher Nolan",
             cast=["Matthew McConaughey"]),
    ])


def test_director_linked_to_movies():
    g = build_graph(tiny_df())
    movies = [v for _, v, d in g.out_edges("person:Christopher Nolan", data=True)
              if d["relation"] == "DIRECTED"]
    assert set(movies) == {movie_key(1), movie_key(2)}


def test_genre_shared_between_movies():
    g = build_graph(tiny_df())
    assert g.in_degree("genre:Science Fiction") == 2


def test_movie_node_has_attributes():
    g = build_graph(tiny_df())
    assert g.nodes[movie_key(1)]["name"] == "Inception"
    assert g.nodes[movie_key(1)]["year"] == 2010


def test_missing_director_creates_no_person_node():
    df = tiny_df()
    df.loc[1, "director"] = float("nan")  # pandas stores a missing value as NaN
    g = build_graph(df)
    assert "person:nan" not in g
    assert g.in_degree(movie_key(2)) == 1  # only the actor, no director edge
