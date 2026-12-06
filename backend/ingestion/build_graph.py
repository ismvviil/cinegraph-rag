"""Build the movie knowledge graph with NetworkX and save it to disk.

Nodes: Movie, Person, Genre.  Edges: ACTED_IN, DIRECTED, HAS_GENRE.
Run from backend/:  python -m ingestion.build_graph
"""
import pickle

import networkx as nx
import pandas as pd

from ingestion.data_loader import DATA_DIR, load_movies

GRAPH_PATH = DATA_DIR / "movie_graph.pkl"


def movie_key(movie_id: int) -> str:
    """Node id for a movie. The same movie_id is stored in ChromaDB metadata."""
    return f"movie:{movie_id}"


def build_graph(df: pd.DataFrame) -> nx.MultiDiGraph:
    """Create the graph from the cleaned dataframe.

    MultiDiGraph because a person can both direct and act in the same movie
    (two edges between the same pair of nodes).
    """
    g = nx.MultiDiGraph()
    for row in df.itertuples():
        m = movie_key(row.id)
        year = None if pd.isna(row.year) else int(row.year)
        g.add_node(m, type="Movie", name=row.title, year=year, rating=row.vote_average)

        for genre in row.genres:
            g.add_node(f"genre:{genre}", type="Genre", name=genre)
            g.add_edge(m, f"genre:{genre}", relation="HAS_GENRE")

        if pd.notna(row.director):  # missing directors are NaN, which is truthy
            g.add_node(f"person:{row.director}", type="Person", name=row.director)
            g.add_edge(f"person:{row.director}", m, relation="DIRECTED")

        for actor in row.cast:
            g.add_node(f"person:{actor}", type="Person", name=actor)
            g.add_edge(f"person:{actor}", m, relation="ACTED_IN")
    return g


def main() -> None:
    g = build_graph(load_movies())
    with open(GRAPH_PATH, "wb") as f:
        pickle.dump(g, f)  # pickle: one line to save/load, keeps Python types

    types = pd.Series([d["type"] for _, d in g.nodes(data=True)]).value_counts()
    relations = pd.Series([d["relation"] for _, _, d in g.edges(data=True)]).value_counts()
    print(f"Saved graph to {GRAPH_PATH}")
    print(f"Nodes: {g.number_of_nodes()}\n{types.to_string()}")
    print(f"Edges: {g.number_of_edges()}\n{relations.to_string()}")


if __name__ == "__main__":
    main()
