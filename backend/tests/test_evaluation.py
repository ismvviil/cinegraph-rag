"""Tests for the evaluation scoring (no LLM or database needed)."""
from evaluation.run_eval import score
from evaluation.questions import QUESTIONS


def test_all_mode_gives_share_found():
    item = dict(mode="all", expected=["Inception", "Memento"])
    assert score(item, "He made Inception (2010).") == 0.5
    assert score(item, "Inception and Memento!") == 1.0


def test_any_mode_needs_one_match():
    item = dict(mode="any", expected=["Gravity", "The Martian"])
    assert score(item, "Try The Martian.") == 1.0
    assert score(item, "Try Titanic.") == 0.0


def test_refuse_mode_detects_refusal():
    item = dict(mode="refuse")
    assert score(item, "I'm sorry, I don’t have that information in my movie data.") == 1.0
    assert score(item, "Prison Break stars Wentworth Miller.") == 0.0


def test_punctuation_and_case_do_not_matter():
    item = dict(mode="all", expected=["Kill Bill: Vol. 1"])
    assert score(item, "kill bill vol 1") == 1.0


def test_every_question_is_well_formed():
    for q in QUESTIONS:
        assert q["mode"] in {"all", "any", "refuse"}
        assert q["mode"] == "refuse" or q["expected"]
