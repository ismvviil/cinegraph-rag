# Evaluation: vector-only RAG vs Graph RAG

21 questions, same LLM and same prompt rules for both systems. Vector-only gets the 10 most similar movies from ChromaDB. Graph RAG gets 5 similar movies plus facts from the knowledge graph.

Scoring is automatic (see `backend/evaluation/questions.py`): *all* = share of the expected items found in the answer, *any* = at least one good recommendation, *refuse* = the bot admits it has no data.

## Score by category

| Category | Questions | Vector-only | Graph RAG |
|---|---|---|---|
| Graph | 6 | 67% | 100% |
| Multi-hop | 3 | 0% | 100% |
| Vector | 5 | 60% | 80% |
| Hybrid | 4 | 75% | 100% |
| Refusal | 3 | 100% | 100% |
| **All** | 21 | **62%** | **95%** |

## Per question

| # | Category | Question | Vector-only | Graph RAG |
|---|---|---|---|---|
| 1 | Graph | Which movies did Christopher Nolan direct? | 0.50 | 1.00 |
| 2 | Graph | Which movies did Quentin Tarantino direct? | 0.50 | 1.00 |
| 3 | Graph | Who directed Titanic? | 1.00 | 1.00 |
| 4 | Graph | Who starred in The Dark Knight? | 1.00 | 1.00 |
| 5 | Graph | Which movies did Brad Pitt and Edward Norton both appear in? | 0.00 | 1.00 |
| 6 | Graph | Which movies have both Tom Hanks and Robin Wright? | 1.00 | 1.00 |
| 7 | Multi-hop | Which actors played in both a Nolan and a Tarantino movie? | 0.00 | 1.00 |
| 8 | Multi-hop | Which actors worked with both Steven Spielberg and Martin Scorsese? | 0.00 | 1.00 |
| 9 | Multi-hop | Which actors appeared in both a Christopher Nolan and a Martin Scorsese movie? | 0.00 | 1.00 |
| 10 | Vector | Recommend a movie about dreams and memory. | 0.00 | 0.00 |
| 11 | Vector | Recommend a movie about a robot who falls in love. | 0.00 | 1.00 |
| 12 | Vector | Funny family movies with talking animals | 1.00 | 1.00 |
| 13 | Vector | Movies about surviving alone in space | 1.00 | 1.00 |
| 14 | Vector | Scary movies about haunted houses | 1.00 | 1.00 |
| 15 | Hybrid | Sci-fi movies with Matt Damon | 1.00 | 1.00 |
| 16 | Hybrid | Action movies with Bruce Willis | 1.00 | 1.00 |
| 17 | Hybrid | Crime movies directed by Martin Scorsese | 1.00 | 1.00 |
| 18 | Hybrid | Sci-fi movies similar to Interstellar with the same actor? | 0.00 | 1.00 |
| 19 | Refusal | Tell me about the TV series Prison Break. | 1.00 | 1.00 |
| 20 | Refusal | Who won the Oscar for best picture in 2030? | 1.00 | 1.00 |
| 21 | Refusal | What is the plot of Avatar 5? | 1.00 | 1.00 |

Full answers are in `evaluation_raw.json`.
