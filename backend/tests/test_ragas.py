"""Tests for the RAGAS evaluation helpers (no LLM, no RAGAS install needed)."""
import math

from evaluation.questions import QUESTIONS
from evaluation.run_ragas import METRICS, average, make_report, make_sample, metrics_for


def sample(category="Graph", system="graph", **scores):
    item = dict(category=category, question="Who directed Titanic?",
                reference="Titanic (1997) was directed by James Cameron.")
    result = dict(answer="James Cameron directed Titanic (1997).", sources=[],
                  contexts=["Titanic (1997): director James Cameron."])
    return {**make_sample(item, system, result), **scores}


def test_sample_has_the_fields_ragas_needs():
    s = sample()
    for field in ["user_input", "response", "retrieved_contexts", "reference"]:
        assert s[field]
    assert isinstance(s["retrieved_contexts"], list)


def test_refusal_skips_context_metrics():
    assert metrics_for(sample(category="Refusal")) == ["faithfulness", "answer_relevancy"]
    assert metrics_for(sample()) == METRICS


def test_average_skips_missing_scores():
    assert average([1.0, None, 0.5, math.nan]) == 0.75
    assert average([None]) is None


def test_report_compares_both_systems():
    rows = [sample(system="vector", faithfulness=0.5, answer_relevancy=0.8, context_precision=0.2,
                   context_recall=0.0),
            sample(system="graph", faithfulness=1.0, answer_relevancy=0.9, context_precision=0.7,
                   context_recall=1.0),
            sample(category="Refusal", system="graph", faithfulness=None, answer_relevancy=0.6)]
    report = make_report(rows)
    assert "| Faithfulness | 0.50 | 1.00 |" in report
    assert "| Refusal | n/a | n/a |" in report  # no vector refusal row, and no context score for refusals


def test_every_question_has_a_reference_answer():
    assert all(q.get("reference") for q in QUESTIONS)
