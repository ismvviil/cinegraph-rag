"""Compare vector-only RAG with Graph RAG on the evaluation questions.

Run from backend/:  python -m evaluation.run_eval
Needs the graph, ChromaDB and the Groq key. Writes docs/evaluation.md and docs/evaluation_raw.json.
Uses about 2 LLM calls per question (about 44 in total).
"""
import json
import re
import time
from collections import defaultdict
from pathlib import Path

from app.graph_store import normalize
from app.llm import LLMError
from app.rag import answer_question
from evaluation.questions import QUESTIONS

DOCS = Path(__file__).resolve().parents[2] / "docs"
REFUSAL = re.compile(r"don.t have|do not have|no information|not in (my|the)|cannot find|can.t find|"
                     r"not available|no data|isn.t in|is not in|unable to find", re.IGNORECASE)


def score(item: dict, answer: str) -> float:
    """0..1 score for one answer, depending on the question mode."""
    if item["mode"] == "refuse":
        return 1.0 if REFUSAL.search(answer) else 0.0
    text = f" {normalize(answer)} "
    found = [e for e in item["expected"] if f" {normalize(e)} " in text]
    if item["mode"] == "any":
        return 1.0 if found else 0.0
    return len(found) / len(item["expected"])


def run_one(question: str, use_graph: bool) -> str:
    """Ask once; retry a couple of times if Groq is busy (rate limit)."""
    for attempt in range(3):
        try:
            return answer_question(question, use_graph=use_graph)["answer"]
        except LLMError as exc:
            print(f"   LLM error ({exc}); retrying in 10 s")
            time.sleep(10)
    return "ERROR: the LLM could not be reached"


def main() -> None:
    rows = []
    for number, item in enumerate(QUESTIONS, 1):
        print(f"[{number}/{len(QUESTIONS)}] {item['question']}")
        vector_answer = run_one(item["question"], use_graph=False)
        graph_answer = run_one(item["question"], use_graph=True)
        rows.append({**item, "vector_answer": vector_answer, "graph_answer": graph_answer,
                     "vector_score": score(item, vector_answer), "graph_score": score(item, graph_answer)})
        print(f"   vector-only {rows[-1]['vector_score']:.2f} | graph rag {rows[-1]['graph_score']:.2f}")

    (DOCS / "evaluation_raw.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    (DOCS / "evaluation.md").write_text(make_report(rows), encoding="utf-8")
    print(f"\nWrote {DOCS / 'evaluation.md'}")


def percent(values: list[float]) -> str:
    return f"{100 * sum(values) / len(values):.0f}%"


def make_report(rows: list[dict]) -> str:
    by_category = defaultdict(list)
    for r in rows:
        by_category[r["category"]].append(r)

    lines = ["# Evaluation: vector-only RAG vs Graph RAG", "",
             f"{len(rows)} questions, same LLM and same prompt rules for both systems. "
             "Vector-only gets the 10 most similar movies from ChromaDB. Graph RAG gets 5 similar movies "
             "plus facts from the knowledge graph.", "",
             "Scoring is automatic (see `backend/evaluation/questions.py`): "
             "*all* = share of the expected items found in the answer, "
             "*any* = at least one good recommendation, *refuse* = the bot admits it has no data.", "",
             "## Score by category", "", "| Category | Questions | Vector-only | Graph RAG |", "|---|---|---|---|"]
    for category, items in by_category.items():
        lines.append(f"| {category} | {len(items)} | {percent([r['vector_score'] for r in items])} "
                     f"| {percent([r['graph_score'] for r in items])} |")
    lines.append(f"| **All** | {len(rows)} | **{percent([r['vector_score'] for r in rows])}** "
                 f"| **{percent([r['graph_score'] for r in rows])}** |")

    lines += ["", "## Per question", "", "| # | Category | Question | Vector-only | Graph RAG |", "|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        lines.append(f"| {i} | {r['category']} | {r['question']} | {r['vector_score']:.2f} | {r['graph_score']:.2f} |")
    lines += ["", "Full answers are in `evaluation_raw.json`."]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    main()
