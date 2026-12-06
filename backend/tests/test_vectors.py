"""Tests for the document/metadata builders (no embedding model needed)."""
import pandas as pd

from ingestion.build_vectors import make_document, make_metadata


def first_row(**overrides):
    data = dict(id=1, title="Inception", year=2010.0, vote_average=8.1,
                genres=["Action", "Science Fiction"], director="Christopher Nolan",
                cast=["Leonardo DiCaprio"], overview="A thief enters dreams.")
    data.update(overrides)
    return next(pd.DataFrame([data]).itertuples())


def test_document_contains_all_parts():
    doc = make_document(first_row())
    for part in ["Inception (2010)", "Action, Science Fiction", "Christopher Nolan",
                 "Leonardo DiCaprio", "A thief enters dreams."]:
        assert part in doc


def test_metadata_links_to_graph_and_has_no_lists():
    meta = make_metadata(first_row())
    assert meta["movie_id"] == 1
    assert meta["genres"] == "Action, Science Fiction"  # string, not list


def test_missing_values_do_not_crash():
    row = first_row(year=float("nan"), director=float("nan"), overview=float("nan"))
    assert "unknown" in make_document(row)
    assert make_metadata(row)["year"] == 0
