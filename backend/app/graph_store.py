"""Load the movie graph and answer graph questions (entities, neighbours, common links)."""
import pickle
import re
import unicodedata
from collections import defaultdict

import networkx as nx

from ingestion.build_graph import GRAPH_PATH

# Words people type that differ from the TMDB genre name
GENRE_ALIASES = {"sci fi": "Science Fiction", "scifi": "Science Fiction",
                 "romcom": "Romance", "animated": "Animation", "cartoon": "Animation"}


def normalize(text: str) -> str:
    """Lowercase, remove accents and punctuation: "Amélie!" -> "amelie"."""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


class GraphStore:
    def __init__(self, graph: nx.MultiDiGraph):
        self.g = graph
        self._build_name_index()

    # ---------- entity detection ----------
    def _build_name_index(self) -> None:
        """Map normalized name -> (node_id, needs_capital). 'needs_capital' is for
        short or ambiguous names (one-word titles, last names): we then require the
        user to write them with a capital letter, so 'dreams' does not match the
        movie "Dreams"."""
        self.index: dict[str, tuple[str, bool]] = {}
        last_names = defaultdict(list)
        for node, data in self.g.nodes(data=True):
            name, kind = normalize(data["name"]), data["type"]
            words = name.split()
            if not name:
                continue
            if kind == "Movie":
                if len(words) == 1 and len(name) < 5:
                    continue  # "Up", "Her", "Heat" would match ordinary words
                self.index.setdefault(name, (node, len(words) == 1))
            elif kind == "Genre":
                self.index[name] = (node, False)
            elif len(words) >= 2:  # Person
                self.index[name] = (node, False)
                last_names[words[-1]].append(node)
        for alias, genre in GENRE_ALIASES.items():
            self.index[alias] = (f"genre:{genre}", False)
        # "Nolan" alone is fine when one person clearly dominates that last name
        # (at least twice as many movies as the next one); otherwise it is ambiguous.
        for last, nodes in last_names.items():
            if len(last) < 4:
                continue
            ranked = sorted(nodes, key=lambda n: -self.g.out_degree(n))
            best = self.g.out_degree(ranked[0])
            runner_up = self.g.out_degree(ranked[1]) if len(ranked) > 1 else 0
            if best >= 2 * runner_up:
                self.index.setdefault(last, (ranked[0], True))

    def detect_entities(self, question: str) -> list[str]:
        """Return node ids of movies / people / genres mentioned in the question.
        Longest names win, so "The Dark Knight Rises" hides "The Dark Knight"."""
        text = f" {normalize(question)} "
        found = []  # (start, end, node)
        for name, (node, needs_capital) in self.index.items():
            pos = text.find(f" {name} ")
            if pos < 0:
                continue
            if needs_capital:
                display = self.g.nodes[node]["name"].split()[-1 if node.startswith("person") else 0]
                if not re.search(rf"\b{re.escape(display)}\b", question):
                    continue
            found.append((pos, pos + len(name) + 2, node))
        found.sort(key=lambda f: -(f[1] - f[0]))
        kept: list[tuple[int, int, str]] = []
        for start, end, node in found:
            if any(start >= s and end <= e for s, e, _ in kept):
                continue  # inside a longer match
            if all(n != node for _, _, n in kept):
                kept.append((start, end, node))
        return [node for _, _, node in sorted(kept)]

    # ---------- small helpers ----------
    def info(self, node: str) -> dict:
        return self.g.nodes[node]

    def movie_label(self, movie: str) -> str:
        d = self.info(movie)
        return f"{d['name']} ({d['year'] or '?'})"

    def movie_id(self, movie: str) -> int:
        return int(movie.split(":", 1)[1])

    # ---------- graph queries ----------
    def movie_details(self, movie: str) -> dict:
        """Director, cast and genres of one movie."""
        director, cast = None, []
        for person, _, d in self.g.in_edges(movie, data=True):
            if d["relation"] == "DIRECTED":
                director = self.info(person)["name"]
            else:
                cast.append(self.info(person)["name"])
        genres = [self.info(g)["name"] for _, g, d in self.g.out_edges(movie, data=True)]
        return {"director": director, "cast": cast, "genres": genres}

    def person_movies(self, person: str) -> list[tuple[str, str]]:
        """(movie, role) pairs for a person, best rated first."""
        pairs = {(m, "directed" if d["relation"] == "DIRECTED" else "acted")
                 for _, m, d in self.g.out_edges(person, data=True)}
        return sorted(pairs, key=lambda p: -(self.info(p[0])["rating"] or 0))

    def movies_with_genre(self, movie: str, genre: str | None) -> bool:
        return genre is None or self.g.has_edge(movie, genre)

    def co_workers(self, person: str) -> dict[str, set[str]]:
        """Other people who share a movie with this person -> the shared movies."""
        result: dict[str, set[str]] = defaultdict(set)
        for movie, _ in self.person_movies(person):
            for other, _, _ in self.g.in_edges(movie, data=True):
                if other != person:
                    result[other].add(movie)
        return result

    def common_connections(self, a: str, b: str) -> list[tuple[str, set[str], set[str]]]:
        """People who worked with BOTH a and b (multi-hop: a -> movie -> X <- movie <- b).
        Returns (person, movies_with_a, movies_with_b)."""
        with_a, with_b = self.co_workers(a), self.co_workers(b)
        both = (set(with_a) & set(with_b)) - {a, b}
        return sorted(((p, with_a[p], with_b[p]) for p in both),
                      key=lambda t: -(len(t[1]) + len(t[2])))

    def shared_movies(self, a: str, b: str) -> list[str]:
        """Movies where both people appear (as director and/or actor)."""
        return [m for m, _ in self.person_movies(a) if self.g.has_edge(b, m)]

    def same_cast_movies(self, movie: str, genre: str | None = None) -> dict[str, list[str]]:
        """For each actor of `movie`: their other movies (optionally of one genre)."""
        result = {}
        for person, _, d in self.g.in_edges(movie, data=True):
            if d["relation"] != "ACTED_IN":
                continue
            others = [m for m, _ in self.person_movies(person)
                      if m != movie and self.movies_with_genre(m, genre)]
            if others:
                result[person] = others
        return result


_store: GraphStore | None = None


def get_graph_store() -> GraphStore:
    """Load the pickled graph once and keep it in memory."""
    global _store
    if _store is None:
        with open(GRAPH_PATH, "rb") as f:
            _store = GraphStore(pickle.load(f))
    return _store
