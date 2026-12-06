"""Tests for entity detection and graph queries on a tiny in-memory graph."""
import pandas as pd

from app.graph_store import GraphStore
from app.rag import graph_facts
from ingestion.build_graph import build_graph


def make_store() -> GraphStore:
    def movie(i, title, genres, director, cast, rating=7.0):
        return dict(id=i, title=title, year=2000 + i, vote_average=rating,
                    genres=genres, director=director, cast=cast)
    df = pd.DataFrame([
        movie(1, "Dream Heist", ["Science Fiction"], "Christopher Nolan", ["Ann Star", "Bob Lead"]),
        movie(2, "Space Trip", ["Science Fiction"], "Christopher Nolan", ["Bob Lead"]),
        movie(3, "Pulp Tales", ["Crime"], "Quentin Tarantino", ["Ann Star"]),
        movie(4, "Dreams", ["Drama"], "Someone Else", ["Cara Min"]),
    ])
    return GraphStore(build_graph(df))


def names(store, question):
    return [store.info(e)["name"] for e in store.detect_entities(question)]


def test_detects_full_name_title_and_genre():
    s = make_store()
    assert names(s, "Did Christopher Nolan make Dream Heist?") == ["Christopher Nolan", "Dream Heist"]
    assert names(s, "Best sci-fi movies?") == ["Science Fiction"]


def test_last_name_needs_capital_letter():
    s = make_store()
    assert names(s, "movies by Tarantino") == ["Quentin Tarantino"]
    assert names(s, "movies by tarantino") == []


def test_single_word_title_ignores_lowercase_word():
    s = make_store()
    assert names(s, "a movie about dreams") == []
    assert names(s, "Have you seen Dreams?") == ["Dreams"]


def test_common_connections_multi_hop():
    s = make_store()
    nolan, tarantino = "person:Christopher Nolan", "person:Quentin Tarantino"
    people = [p for p, _, _ in s.common_connections(nolan, tarantino)]
    assert people == ["person:Ann Star"]  # Bob only worked with Nolan


def test_graph_facts_lists_directed_movies():
    s = make_store()
    lines, movies = graph_facts(s, ["person:Christopher Nolan"])
    assert "Dream Heist" in lines[0] and "Space Trip" in lines[0]
    assert set(movies) == {"movie:1", "movie:2"}


def test_sources_only_include_movies_named_in_the_answer():
    from app.rag import pick_sources
    s = make_store()
    graph_movies = ["movie:1", "movie:2"]
    hits = [{"movie_id": 4, "title": "Dreams", "year": 2004, "rating": 7.0, "genres": "Drama"}]
    answer = "Nolan directed Space Trip (2002) and Dream Heist."
    titles = [x["title"] for x in pick_sources(s, answer, graph_movies, hits)]
    assert titles == ["Space Trip", "Dream Heist"]  # order of appearance; "Dreams" not named


def test_refusal_has_no_sources():
    from app.rag import pick_sources
    s = make_store()
    hits = [{"movie_id": 4, "title": "Dreams", "year": 2004, "rating": 7.0, "genres": "Drama"}]
    assert pick_sources(s, "I don't have that information in my movie data.", [], hits) == []
