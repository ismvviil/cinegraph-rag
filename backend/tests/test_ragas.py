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
            sample(category="Refusal", system="graph", faithfulness=0.0, answer_relevancy=0.0)]
    report = make_report(rows)
    assert "| Faithfulness | 0.50 | 1.00 |" in report  # the refusal's 0.0 is not in the overall score
    assert "| Refusal | n/a | 0.00 |" in report  # refusals still appear in the tables by category


def test_every_question_has_a_reference_answer():
    assert all(q.get("reference") for q in QUESTIONS)


def test_sample_has_two_questions_per_category():
    from collections import Counter
    from evaluation.run_ragas import RAGAS_SAMPLE
    by_text = {q["question"]: q["category"] for q in QUESTIONS}
    assert all(text in by_text for text in RAGAS_SAMPLE)  # no typo in a question
    assert set(Counter(by_text[t] for t in RAGAS_SAMPLE).values()) == {2}


def test_select_samples_keeps_sample_unless_all():
    from evaluation.run_ragas import RAGAS_SAMPLE, select_samples
    rows = [dict(user_input=RAGAS_SAMPLE[0]), dict(user_input="Who directed Titanic?")]
    assert select_samples(rows, use_all=False) == rows[:1]
    assert select_samples(rows, use_all=True) == rows


def test_retry_wait_reads_groq_message():
    from evaluation.run_ragas import RETRY_WAIT, retry_wait
    assert retry_wait("Please try again in 13m44.688s. Need more tokens?") == 13 * 60 + 44.688 + 5
    assert retry_wait("Please try again in 2.5s") == 7.5
    assert retry_wait('"retryDelay": "37s"') == 42  # Gemini format
    assert retry_wait("Please retry in 12.5s.") == 17.5
    assert retry_wait("Connection reset") == RETRY_WAIT
