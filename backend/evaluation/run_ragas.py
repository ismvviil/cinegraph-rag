"""RAGAS evaluation: score vector-only RAG and Graph RAG with the 4 standard RAG metrics.

Run from backend/ (after `pip install -r requirements-eval.txt`):
    python -m evaluation.run_ragas            # answer the questions, then score them
    python -m evaluation.run_ragas --fresh    # ask the chatbot again instead of reusing saved answers

The 4 metrics (each from 0 to 1, higher is better):
- faithfulness       : are the claims in the answer supported by the retrieved context? (no hallucination)
- answer_relevancy   : does the answer address the question?
- context_precision  : are the useful contexts ranked first in what we retrieved?
- context_recall     : does the retrieved context contain everything in the reference answer?

RAGAS uses an LLM as a "judge" (Groq, a smaller model than the chatbot's, so the bot
does not fully grade itself) and an embedding model (the same local MiniLM model as ChromaDB).

Quota-friendly: the chatbot answers are saved to data/ragas_answers.json and every judge
call is cached in data/ragas_cache/, so re-running after a rate-limit error continues
where it stopped instead of paying again.

Writes docs/ragas_evaluation.md and docs/ragas_scores.csv.
"""
import argparse
import asyncio
import csv
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

from app.config import BACKEND_DIR, GROQ_API_KEY
from evaluation.questions import QUESTIONS

DATA = BACKEND_DIR.parent / "data"
DOCS = BACKEND_DIR.parent / "docs"
ANSWERS_FILE = DATA / "ragas_answers.json"
CACHE_DIR = DATA / "ragas_cache"

JUDGE_MODEL = os.getenv("RAGAS_JUDGE_MODEL", "openai/gpt-oss-20b")
GROQ_BASE_URL = "https://api.groq.com/openai/v1"

METRICS = ["faithfulness", "answer_relevancy", "context_precision", "context_recall"]
# A refusal question has nothing to retrieve, so the context metrics make no sense for it.
CONTEXT_METRICS = {"context_precision", "context_recall"}
SYSTEMS = {"vector": "Vector-only RAG", "graph": "Graph RAG"}
RETRIES = 3       # attempts per metric when the judge call fails
RETRY_WAIT = 60   # seconds; Groq's free tier limits tokens per minute


# ---------- Step 1: get the chatbot's answers and the contexts it used ----------

def collect_answers(fresh: bool) -> list[dict]:
    """One sample per (question, system). Saved to disk so scoring can be re-run for free."""
    if ANSWERS_FILE.exists() and not fresh:
        print(f"Reusing saved answers from {ANSWERS_FILE.name} (use --fresh to ask again)")
        return json.loads(ANSWERS_FILE.read_text(encoding="utf-8"))

    from app.rag import answer_question  # imported here: loading the graph is slow

    samples = []
    for number, item in enumerate(QUESTIONS, 1):
        print(f"[{number}/{len(QUESTIONS)}] {item['question']}")
        for system in SYSTEMS:
            result = answer_question(item["question"], use_graph=(system == "graph"))
            samples.append(make_sample(item, system, result))
    ANSWERS_FILE.write_text(json.dumps(samples, indent=2, ensure_ascii=False), encoding="utf-8")
    return samples


def make_sample(item: dict, system: str, result: dict) -> dict:
    """The 4 fields RAGAS needs, plus labels for the report."""
    return {"category": item["category"], "system": system, "user_input": item["question"],
            "response": result["answer"], "retrieved_contexts": result["contexts"],
            "reference": item["reference"]}


def metrics_for(sample: dict) -> list[str]:
    """Which metrics apply to this sample."""
    if sample["category"] == "Refusal":
        return [m for m in METRICS if m not in CONTEXT_METRICS]
    return METRICS


# ---------- Step 2: score the answers with RAGAS ----------

def make_embeddings():
    """Give RAGAS the same embedding model ChromaDB uses (all-MiniLM-L6-v2, runs locally,
    so no extra download and no extra API). RAGAS is imported here, not at the top,
    so the tests can import this file without RAGAS installed."""
    from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
    from ragas.embeddings.base import BaseRagasEmbedding

    class ChromaEmbeddings(BaseRagasEmbedding):
        def __init__(self):
            super().__init__()
            self.model = DefaultEmbeddingFunction()

        def embed_text(self, text: str, **kwargs) -> list[float]:
            return [float(x) for x in self.model([text])[0]]

        async def aembed_text(self, text: str, **kwargs) -> list[float]:
            return self.embed_text(text)

    return ChromaEmbeddings()


def build_metrics() -> dict:
    """Create the judge LLM and the 4 RAGAS metric objects."""
    from openai import AsyncOpenAI
    from ragas.cache import DiskCacheBackend
    from ragas.llms import llm_factory
    from ragas.metrics.collections import (AnswerRelevancy, ContextPrecisionWithReference,
                                           ContextRecall, Faithfulness)

    if not GROQ_API_KEY:
        sys.exit("GROQ_API_KEY is missing. Add it to backend/.env")
    # max_retries: the OpenAI client waits and retries by itself when Groq says "rate limit".
    client = AsyncOpenAI(api_key=GROQ_API_KEY, base_url=GROQ_BASE_URL, max_retries=8, timeout=120)
    judge = llm_factory(JUDGE_MODEL, client=client, cache=DiskCacheBackend(str(CACHE_DIR)),
                        temperature=0)
    return {
        "faithfulness": Faithfulness(llm=judge),
        "answer_relevancy": AnswerRelevancy(llm=judge, embeddings=make_embeddings()),
        "context_precision": ContextPrecisionWithReference(llm=judge),
        "context_recall": ContextRecall(llm=judge),
    }


async def score_sample(metrics: dict, sample: dict) -> dict:
    """Run every applicable metric on one sample. A failed metric is recorded as None."""
    inputs = {
        "faithfulness": dict(user_input=sample["user_input"], response=sample["response"],
                             retrieved_contexts=sample["retrieved_contexts"]),
        "answer_relevancy": dict(user_input=sample["user_input"], response=sample["response"]),
        "context_precision": dict(user_input=sample["user_input"], reference=sample["reference"],
                                  retrieved_contexts=sample["retrieved_contexts"]),
        "context_recall": dict(user_input=sample["user_input"], reference=sample["reference"],
                               retrieved_contexts=sample["retrieved_contexts"]),
    }
    scores = {}
    for name in metrics_for(sample):
        scores[name] = None  # stays None if every attempt fails (shown as n/a in the report)
        for attempt in range(1, RETRIES + 1):
            try:
                result = await metrics[name].ascore(**inputs[name])
                scores[name] = float(result.value)
                break
            except Exception as exc:  # usually Groq's per-minute token limit: wait, then try again
                print(f"   {name} failed (attempt {attempt}/{RETRIES}): {type(exc).__name__}: {str(exc)[:120]}")
                if attempt < RETRIES:
                    await asyncio.sleep(RETRY_WAIT)
    return scores


async def score_all(samples: list[dict]) -> list[dict]:
    metrics = build_metrics()
    rows = []
    for number, sample in enumerate(samples, 1):
        print(f"[{number}/{len(samples)}] {SYSTEMS[sample['system']]}: {sample['user_input']}")
        scores = await score_sample(metrics, sample)
        print("   " + "  ".join(f"{m}={fmt(scores.get(m))}" for m in METRICS))
        rows.append({**sample, **scores})
    return rows


# ---------- Step 3: report ----------

def average(values: list) -> float | None:
    """Mean of the valid scores (None and NaN are skipped: metric not applicable or failed)."""
    valid = [v for v in values if v is not None and not math.isnan(v)]
    return sum(valid) / len(valid) if valid else None


def fmt(value: float | None) -> str:
    return "n/a" if value is None or math.isnan(value) else f"{value:.2f}"


def make_report(rows: list[dict]) -> str:
    """Markdown report: overall table, then one table per metric by category."""
    lines = ["# RAGAS evaluation: vector-only RAG vs Graph RAG", "",
             f"{len(rows) // len(SYSTEMS)} questions, each answered by both systems "
             f"(same chatbot LLM, same prompt rules). Judge LLM: `{JUDGE_MODEL}` on Groq. "
             "Embeddings: all-MiniLM-L6-v2 (same as ChromaDB).", "",
             "Scores go from 0 to 1 (higher is better). *n/a*: metric not applicable "
             "(context metrics are skipped for refusal questions, which have nothing to retrieve) "
             "or the judge call failed.", "",
             "| Metric | What it checks |", "|---|---|",
             "| Faithfulness | Every claim in the answer is supported by the retrieved context (no hallucination) |",
             "| Answer relevancy | The answer addresses the question |",
             "| Context precision | The useful contexts are ranked at the top of what was retrieved |",
             "| Context recall | The retrieved context contains everything in the reference answer |", "",
             "## Overall", "", "| Metric | " + " | ".join(SYSTEMS.values()) + " |",
             "|---|" + "---|" * len(SYSTEMS)]
    for metric in METRICS:
        cells = [fmt(average([r.get(metric) for r in rows if r["system"] == s])) for s in SYSTEMS]
        lines.append(f"| {metric.replace('_', ' ').capitalize()} | " + " | ".join(cells) + " |")

    categories = list(dict.fromkeys(r["category"] for r in rows))
    for metric in METRICS:
        lines += ["", f"## {metric.replace('_', ' ').capitalize()} by category", "",
                  "| Category | " + " | ".join(SYSTEMS.values()) + " |", "|---|" + "---|" * len(SYSTEMS)]
        for category in categories:
            cells = [fmt(average([r.get(metric) for r in rows
                                  if r["system"] == s and r["category"] == category])) for s in SYSTEMS]
            lines.append(f"| {category} | " + " | ".join(cells) + " |")
    lines += ["", "Per-question scores are in `ragas_scores.csv`."]
    return "\n".join(lines) + "\n"


def write_csv(rows: list[dict], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["system", "category", "question", *METRICS])
        for r in rows:
            writer.writerow([r["system"], r["category"], r["user_input"], *(fmt(r.get(m)) for m in METRICS)])


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fresh", action="store_true", help="ask the chatbot again instead of reusing answers")
    parser.add_argument("--limit", type=int, help="only score the first N samples (quick test)")
    args = parser.parse_args()

    samples = collect_answers(args.fresh)[: args.limit]
    rows = asyncio.run(score_all(samples))
    (DOCS / "ragas_evaluation.md").write_text(make_report(rows), encoding="utf-8")
    write_csv(rows, DOCS / "ragas_scores.csv")
    print(f"\nWrote {DOCS / 'ragas_evaluation.md'} and ragas_scores.csv")


if __name__ == "__main__":
    main()
