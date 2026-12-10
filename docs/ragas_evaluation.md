# RAGAS evaluation: vector-only RAG vs Graph RAG

10 questions, each answered by both systems (same chatbot LLM, same prompt rules). Judge LLM: `gemini-2.5-flash` (Google Gemini). Embeddings: all-MiniLM-L6-v2 (same as ChromaDB). This is a sample of 10 of the 21 evaluation questions (2 per category), because RAGAS needs many judge calls and the free API tiers limit them per day.

Scores go from 0 to 1 (higher is better). *n/a*: metric not applicable (context metrics are skipped for refusal questions, which have nothing to retrieve) or the judge call failed.

| Metric | What it checks |
|---|---|
| Faithfulness | Every claim in the answer is supported by the retrieved context (no hallucination) |
| Answer relevancy | The answer addresses the question |
| Context precision | The useful contexts are ranked at the top of what was retrieved |
| Context recall | The retrieved context contains everything in the reference answer |

## Overall (refusal questions excluded)

RAGAS gives 0 by design to an answer like "I don't have that information": answer relevancy flags it as evasive and faithfulness finds no supported claim. So it cannot reward a correct refusal, and refusal questions are left out of these averages (they still appear in the tables by category). The simpler evaluation (`evaluation.md`) checks refusals: both systems refuse correctly.

| Metric | Vector-only RAG | Graph RAG |
|---|---|---|
| Faithfulness | 0.88 | 0.89 |
| Answer relevancy | 0.53 | 0.71 |
| Context precision | 0.15 | 0.59 |
| Context recall | 0.06 | 0.81 |

## Faithfulness by category

| Category | Vector-only RAG | Graph RAG |
|---|---|---|
| Graph | 1.00 | 1.00 |
| Multi-hop | 1.00 | 0.92 |
| Vector | 1.00 | 1.00 |
| Hybrid | 0.50 | 0.62 |
| Refusal | 0.00 | 0.00 |

## Answer relevancy by category

| Category | Vector-only RAG | Graph RAG |
|---|---|---|
| Graph | 0.46 | 0.70 |
| Multi-hop | 0.82 | 0.91 |
| Vector | 0.39 | 0.45 |
| Hybrid | 0.46 | 0.80 |
| Refusal | 0.00 | 0.00 |

## Context precision by category

| Category | Vector-only RAG | Graph RAG |
|---|---|---|
| Graph | 0.00 | 0.72 |
| Multi-hop | 0.05 | 0.25 |
| Vector | 0.56 | 0.50 |
| Hybrid | 0.00 | 0.90 |
| Refusal | n/a | n/a |

## Context recall by category

| Category | Vector-only RAG | Graph RAG |
|---|---|---|
| Graph | 0.00 | 1.00 |
| Multi-hop | 0.00 | 1.00 |
| Vector | 0.25 | 0.25 |
| Hybrid | 0.00 | 1.00 |
| Refusal | n/a | n/a |

Per-question scores are in `ragas_scores.csv`.
