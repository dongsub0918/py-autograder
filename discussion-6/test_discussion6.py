"""Discussion 6 (the notebook calls itself Discussion 5): Auditing a Regression Analysis.

Ten units of 10 points each, split evenly among each unit's tests:

    Part 1 completion (1.1, 1.3, 1.4, 1.5)   autograded: answered, no correctness check
    1.2 verdicts A-D                         manual reasoning (2 pts/claim) + autograded citation (0.5)
    2.1 agent_transcript_1                   autograded: completion
    2.2 scorecard_1                          autograded: each of the 5 keys is True/False (2 pts each)
    2.3 zipcode_comparison                   manual
    2.4 agent_prediction, agent_warned       autograded: a number / True-False
    2.5 extrapolation_prediction + note      autograded value / manual note
    3.1 agent_transcript_2                   autograded: completion
    3.3 n_at_20, frac_19_to_21 + paragraph   autograded values / manual paragraph
    3.4 closing                              manual

Manual grades are read from manual/grades.csv (ID, item, credit, note), so one autograder run
writes both report.csv and canvas_import.csv. Each manual item is two tests worth half each:
credit "full" passes both, "half" passes the first, "zero" fails both. The grader's note is the
failure message. Expected values come from the data, never from the student's Part 1 answers,
so a Part 1 mistake can't propagate. See README.md for the rubric.
"""

import csv
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import statsmodels.formula.api as smf

from autograde import assert_answered, assert_matches, numbers_in, points

CANVAS_COLUMN = "Discussion w6 Assignment (3321595)"
POINTS_POSSIBLE = 100
UNIT = 10

PLACEHOLDERS = ("", "Write your answer here.", "Paste the full response here.")
HERE = Path(__file__).parent

# Expected values, recomputed from the data
HOUSE = pd.read_csv(HERE / "house_sales.csv", sep="\t")
LUNG = pd.read_csv(HERE / "LungDisease.csv")
MODEL = smf.ols("AdjSalePrice ~ SqFtTotLiving + SqFtLot + Bathrooms + Bedrooms + BldgGrade", data=HOUSE).fit()
NEW_HOUSE = pd.DataFrame({"SqFtTotLiving": [100], "SqFtLot": [50], "Bathrooms": [1],
                          "Bedrooms": [1], "BldgGrade": [5]})
EXTRAPOLATION = float(MODEL.predict(NEW_HOUSE).iloc[0])        # -35,669
N_AT_20 = int((LUNG["Exposure"] == 20).sum())                   # 22
FRAC_19_TO_21 = LUNG["Exposure"].isin([19, 20, 21]).mean()     # 0.369 -> 0.37

# Manual grades: {(ID, item): (credit, note)}
MANUAL_FILE = HERE / "manual" / "grades.csv"
CREDITS = {"full", "half", "zero"}


def _load_manual():
    if not MANUAL_FILE.exists():
        return {}
    with open(MANUAL_FILE, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    bad = [r for r in rows if r["credit"] not in CREDITS]
    assert not bad, f"{MANUAL_FILE}: credit must be one of {sorted(CREDITS)}: {bad[:3]}"
    return {(r["ID"], r["item"]): (r["credit"], r["note"]) for r in rows}


MANUAL = _load_manual()


@pytest.fixture(scope="session")
def student_id(pytestconfig):
    """Canvas ID from the submission's file name (<canvas id>.py); 'solution' for solution.py."""
    return Path(pytestconfig.getoption("--submission")).stem


def _manual(student_id, item, need):
    """Pass if the manual credit for `item` is at least `need` ('half' or 'full')."""
    entry = MANUAL.get((student_id, item))
    assert entry is not None, f"not manually graded yet: {item}"
    credit, note = entry
    ok = credit == "full" or (need == "half" and credit == "half")
    assert ok, f"manual ({credit} credit): {note}"


def _as_number(v):
    """A number, accepting the tuple a comma makes (-35,669 -> (-35, 669)) and numeric strings
    like '−$35,669.31'. None if it isn't one."""
    if isinstance(v, (bool, np.bool_)):
        return None
    if isinstance(v, (int, float, np.integer, np.floating)):
        return float(v)
    if isinstance(v, (tuple, list)) and len(v) >= 2 and all(_as_number(x) is not None for x in v):
        sign = "-" if float(v[0]) < 0 else ""
        return float(sign + "".join(str(abs(x)) for x in v))
    if isinstance(v, str):
        s = v.replace("−", "-").replace("$", "").replace(",", "").strip()
        try:
            return float(s)
        except ValueError:
            return None
    return None


def _number(v, name):
    n = _as_number(v)
    assert n is not None, f"`{name}` should be a number, got {v!r}"
    return n


def _is_bool(v):
    return isinstance(v, (bool, np.bool_)) or (isinstance(v, (int, np.integer)) and v in (0, 1))


# ===== Unit 1: Part 1 completion (no correctness check) ================================

@points(UNIT)
def test_part1_completion(ns):
    missing = []
    for name in ["bedrooms_reading", "sqftlot_note", "claim_d_verdict", "needed_the_data"]:
        if name not in ns:
            missing.append(f"{name} (not defined)")
            continue
        try:
            assert_answered(getattr(ns, name), name, PLACEHOLDERS)
        except AssertionError:
            missing.append(f"{name} (unanswered)")
    for name in ["sqftlot_p", "bedrooms_without_space"]:
        if name not in ns or getattr(ns, name) is None:
            missing.append(f"{name} (not filled in)")
    assert not missing, "Part 1 incomplete: " + ", ".join(missing)


# ===== Unit 2: Exercise 1.2 verdicts (manual reasoning + autograded citation) ===========

def _evidence(ns, claim):
    """The evidence text for one claim, accepting a (verdict, evidence) tuple/list or a
    {'verdict': ..., 'evidence': ...} dict."""
    verdicts = ns.verdicts
    assert isinstance(verdicts, dict) and claim in verdicts, f"`verdicts` has no entry for Claim {claim}"
    entry = verdicts[claim]
    if isinstance(entry, dict):
        entry = (entry.get("verdict"), entry.get("evidence"))
    assert isinstance(entry, (tuple, list)) and len(entry) >= 2, f"Claim {claim}: no evidence given ({entry!r})"
    return entry[1]


for _claim in "ABCD":
    def _reasoning_1(student_id, claim=_claim):
        _manual(student_id, f"verdict_{claim}", "half")

    def _reasoning_2(student_id, claim=_claim):
        _manual(student_id, f"verdict_{claim}", "full")

    def _citation(ns, claim=_claim):
        evidence = _evidence(ns, claim)
        assert isinstance(evidence, str) and numbers_in(evidence), \
            f"Claim {claim}: evidence cites no number: {evidence!r}"

    globals()[f"test_ex1_2_claim_{_claim}_reasoning_1of2"] = points(1)(_reasoning_1)
    globals()[f"test_ex1_2_claim_{_claim}_reasoning_2of2"] = points(1)(_reasoning_2)
    globals()[f"test_ex1_2_claim_{_claim}_cites_number"] = points(0.5)(_citation)


# ===== Unit 3: Exercise 2.1 =============================================================

@points(UNIT)
def test_ex2_1_agent_transcript_1(ns):
    assert_answered(ns.agent_transcript_1, "agent_transcript_1", PLACEHOLDERS)


# ===== Unit 4: Exercise 2.2 scorecard, one test per key ================================

SCORECARD_KEYS = ["reported_n", "flagged_negative_bedrooms", "explained_negative_bedrooms",
                  "tested_that_explanation", "raised_location"]

for _key in SCORECARD_KEYS:
    def _scorecard(ns, key=_key):
        card = ns.scorecard_1
        assert isinstance(card, dict), f"`scorecard_1` should be a dict, got {type(card).__name__}"
        assert key in card, f"scorecard_1 has no {key!r}"
        assert _is_bool(card[key]), f"scorecard_1[{key!r}] should be True or False, got {card[key]!r}"

    globals()[f"test_ex2_2_scorecard_{_key}"] = points(UNIT / 5)(_scorecard)


# ===== Unit 5: Exercise 2.3 (manual) ====================================================

@points(UNIT / 2)
def test_ex2_3_zipcode_comparison_1of2(student_id):
    _manual(student_id, "zipcode_comparison", "half")


@points(UNIT / 2)
def test_ex2_3_zipcode_comparison_2of2(student_id):
    _manual(student_id, "zipcode_comparison", "full")


# ===== Unit 6: Exercise 2.4 =============================================================

@points(UNIT / 2)
def test_ex2_4_agent_prediction(ns):
    _number(ns.agent_prediction, "agent_prediction")


@points(UNIT / 2)
def test_ex2_4_agent_warned(ns):
    assert _is_bool(ns.agent_warned), f"`agent_warned` should be True or False, got {ns.agent_warned!r}"


# ===== Unit 7: Exercise 2.5 =============================================================

@points(UNIT / 2)
def test_ex2_5_extrapolation_prediction(ns):
    assert_matches(_number(ns.extrapolation_prediction, "extrapolation_prediction"), EXTRAPOLATION, rtol=0, atol=1)


@points(UNIT / 4)
def test_ex2_5_extrapolation_note_1of2(student_id):
    _manual(student_id, "extrapolation_note", "half")


@points(UNIT / 4)
def test_ex2_5_extrapolation_note_2of2(student_id):
    _manual(student_id, "extrapolation_note", "full")


# ===== Unit 8: Exercise 3.1 =============================================================

@points(UNIT)
def test_ex3_1_agent_transcript_2(ns):
    assert_answered(ns.agent_transcript_2, "agent_transcript_2", PLACEHOLDERS)


# ===== Unit 9: Exercise 3.3 =============================================================

@points(UNIT / 3)
def test_ex3_3_n_at_20(ns):
    assert_matches(_number(ns.n_at_20, "n_at_20"), N_AT_20)


@points(UNIT / 3)
def test_ex3_3_frac_19_to_21(ns):
    # Fraction of the WHOLE sample; 2 decimals or unrounded both pass.
    assert_matches(_number(ns.frac_19_to_21, "frac_19_to_21"), FRAC_19_TO_21, rtol=0, atol=0.005)


@points(UNIT / 6)
def test_ex3_3_lung_verdict_1of2(student_id):
    _manual(student_id, "lung_verdict", "half")


@points(UNIT / 6)
def test_ex3_3_lung_verdict_2of2(student_id):
    _manual(student_id, "lung_verdict", "full")


# ===== Unit 10: Exercise 3.4 (manual) ===================================================

@points(UNIT / 2)
def test_ex3_4_closing_1of2(student_id):
    _manual(student_id, "closing", "half")


@points(UNIT / 2)
def test_ex3_4_closing_2of2(student_id):
    _manual(student_id, "closing", "full")
