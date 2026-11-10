"""Discussion 4: Correlation and simple linear regression.

Graded: Part 2 (Homework, Exercises 6-12) and Part 3 (Exercises 13-15). Each exercise is worth
the same, split evenly among its tests. Variable names must match exactly.

Expected values are recomputed from world_happiness.csv. Coefficients use rtol=1e-3 so that
values copied from the summary table (4 significant digits) still pass.

Ex 14 and Ex 15 are a proposal pending discussion with the professor; see README.md.
"""

import re
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from autograde import (assert_fitted_model, assert_matches, assert_mentions, assert_number_in,
                       assert_scatter, assert_text, points)

CANVAS_COLUMN = "Discussion Assignment #2 (3317196)"
POINTS_POSSIBLE = 100
PER_EXERCISE = POINTS_POSSIBLE / 10  # Exercises 6-15

COEF_RTOL = 1e-3       # coefficients read off the summary table
RESIDUAL_ATOL = 0.005  # Ex 14: residual, absolute (residuals can be close to 0)
R_ATOL = 0.01          # Ex 15: r written as 0.74 or 0.743

# Expected values
DATA = pd.read_csv(Path(__file__).with_name("world_happiness.csv"))
DATA["log_gdp"] = np.log10(DATA["gdp_per_cap"])
COMPLETE = DATA.dropna(subset=["happiness_score", "life_expectancy"])
N_TOTAL = len(DATA)
N_COMPLETE = len(COMPLETE)
R = DATA["life_expectancy"].corr(DATA["happiness_score"])
MODEL1 = smf.ols("happiness_score ~ life_expectancy", data=DATA).fit()
MODEL2 = smf.ols("happiness_score ~ gdp_per_cap", data=DATA).fit()
MODEL3 = smf.ols("happiness_score ~ log_gdp", data=DATA).fit()
B0, B1 = MODEL1.params["Intercept"], MODEL1.params["life_expectancy"]


def predict1(life_expectancy):
    return B0 + B1 * life_expectancy


# ===== Part 2 ==========================================================================

# Exercise 6: missing data audit.
@points(PER_EXERCISE / 3)
def test_ex6_n_total(ns):
    assert_matches(ns.n_total, N_TOTAL)


@points(PER_EXERCISE / 3)
def test_ex6_n_complete(ns):
    assert_matches(ns.n_complete, N_COMPLETE)


@points(PER_EXERCISE / 3)
def test_ex6_n_dropped(ns):
    assert_matches(ns.n_dropped, N_TOTAL - N_COMPLETE)


# Exercise 7: scatter of gdp_per_cap (raw, not logged) vs happiness_score.
@points(PER_EXERCISE)
def test_ex7_gdp_scatter(src):
    assert_scatter(src, x="gdp_per_cap", y="happiness_score", x_excludes=("log",))


# Exercise 8: regression of happiness_score on gdp_per_cap.
@points(PER_EXERCISE / 3)
def test_ex8_model2(ns):
    assert_fitted_model(ns.model2, MODEL2, "gdp_per_cap", rtol=COEF_RTOL)


@points(PER_EXERCISE / 3)
def test_ex8_b0_gdp(ns):
    assert_matches(ns.b0_gdp, MODEL2.params["Intercept"], rtol=COEF_RTOL)


@points(PER_EXERCISE / 3)
def test_ex8_b1_gdp(ns):
    assert_matches(ns.b1_gdp, MODEL2.params["gdp_per_cap"], rtol=COEF_RTOL)


# Exercise 9: coefficient sentence for the GDP model. The slope (~0.0000413) must survive
# formatting: "0.000041" or "4.13e-05" pass, "0.000" doesn't.
@points(PER_EXERCISE)
def test_ex9_coef_sentence_gdp(ns):
    assert_text(ns.coef_sentence_gdp, "coef_sentence_gdp")
    assert_mentions(ns.coef_sentence_gdp, "associated with", "on average")
    assert_number_in(ns.coef_sentence_gdp, MODEL2.params["gdp_per_cap"], what="slope")


# Exercise 10: scatter of log_gdp vs happiness_score (np.log10(...) inline also counts).
@points(PER_EXERCISE)
def test_ex10_log_gdp_scatter(src):
    assert_scatter(src, x=("log", "gdp"), y="happiness_score")


# Exercise 11: regression of happiness_score on log_gdp.
@points(PER_EXERCISE / 3)
def test_ex11_model3(ns):
    assert_fitted_model(ns.model3, MODEL3, "log_gdp", rtol=COEF_RTOL)


@points(PER_EXERCISE / 3)
def test_ex11_b0_log(ns):
    assert_matches(ns.b0_log, MODEL3.params["Intercept"], rtol=COEF_RTOL)


@points(PER_EXERCISE / 3)
def test_ex11_b1_log(ns):
    assert_matches(ns.b1_log, MODEL3.params["log_gdp"], rtol=COEF_RTOL)


# Exercise 12: coefficient sentence for the log model, phrased as a tenfold increase.
@points(PER_EXERCISE)
def test_ex12_coef_sentence_log(ns):
    assert_text(ns.coef_sentence_log, "coef_sentence_log")
    assert_mentions(ns.coef_sentence_log, "associated with", "on average",
                    ("tenfold", "ten-fold", "ten times", "10x", "10 times", "10-fold"))
    assert_number_in(ns.coef_sentence_log, MODEL3.params["log_gdp"], what="slope")


# ===== Part 3 ==========================================================================

# Exercise 13: predictions from model1 (life expectancy).
@points(PER_EXERCISE / 2)
def test_ex13_pred_70(ns):
    assert_matches(ns.pred_70, predict1(70), rtol=COEF_RTOL)


@points(PER_EXERCISE / 2)
def test_ex13_pred_80(ns):
    assert_matches(ns.pred_80, predict1(80), rtol=COEF_RTOL)


# Exercise 14 (PROPOSAL, see README): "close to 70" is vague, so how close isn't graded. The
# country only has to exist in the data (with both values, so a residual exists); the other
# two variables are graded on their values for that country.
def _chosen_country(name):
    """The data row for the student's `country_near_70` (case/whitespace-insensitive)."""
    assert_text(name, "country_near_70")
    rows = DATA[DATA["country"].str.casefold() == name.strip().casefold()]
    assert len(rows), f"country_near_70 = {name!r} isn't a country in the dataset"
    row = rows.iloc[0]
    missing = [c for c in ("happiness_score", "life_expectancy") if pd.isna(row[c])]
    assert not missing, f"{row['country']} has no {' or '.join(missing)} in the data, so it has no residual"
    return row


# Flag only (0 points): naming a real country isn't worth points by itself, but it's needed
# for the two tests below, so a failure here explains why they failed too.
@points(0)
def test_ex14_country_near_70(ns):
    _chosen_country(ns.country_near_70)


@points(PER_EXERCISE / 2)
def test_ex14_actual_happiness(ns):
    row = _chosen_country(ns.country_near_70)
    assert_matches(ns.actual_happiness, row["happiness_score"], rtol=COEF_RTOL)


# Graded on value only: either correct value passes, however it was computed. The prompt
# allows two: actual - prediction at the country's own life expectancy (the solution's), or
# actual - pred_70 ("how far off was the prediction").
@points(PER_EXERCISE / 2)
def test_ex14_residual_70(ns):
    row = _chosen_country(ns.country_near_70)
    actual = row["happiness_score"]
    own, at_70 = actual - predict1(row["life_expectancy"]), actual - predict1(70)
    got = ns.residual_70
    assert any(np.isclose(got, e, rtol=0, atol=RESIDUAL_ATOL) for e in (own, at_70)), \
        (f"residual_70 = {got!r}; for {row['country']} expected {own:.4f} (vs. its own life expectancy) "
         f"or {at_70:.4f} (vs. pred_70). Sign is actual minus predicted.")


# Exercise 15 (PROPOSAL, see README): report paragraph. Keyword checks only; the quality of the
# writing isn't graded.
NEGATION = re.compile(r"\b(not|cannot|can't|can not|doesn't|does not|don't|do not|isn't|is not|"
                      r"no|never|without)\b", re.IGNORECASE)
CONFOUNDER = ("confound", "third factor", "third variable", "lurking", "other factor", "other variable")


def _sentences(text):
    # Split after . ! ? followed by whitespace, so decimals like 0.743 stay whole.
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]


@points(PER_EXERCISE / 3)
def test_ex15_report_phrases(ns):
    assert_text(ns.report_paragraph, "report_paragraph")
    assert_mentions(ns.report_paragraph, "associated with", "on average")


@points(PER_EXERCISE / 3)
def test_ex15_report_numbers(ns):
    assert_text(ns.report_paragraph, "report_paragraph")
    assert_number_in(ns.report_paragraph, R, rtol=0, atol=R_ATOL, what="r")
    assert_number_in(ns.report_paragraph, B1, what="slope b1")


# A sentence that mentions causation together with a negation ("cannot say ... causes"), or a
# mention of confounding ("a third factor"). "Life expectancy causes happiness" fails.
@points(PER_EXERCISE / 3)
def test_ex15_report_causal_caveat(ns):
    text = ns.report_paragraph
    assert_text(text, "report_paragraph")
    negated_cause = any("caus" in s.lower() and NEGATION.search(s) for s in _sentences(text))
    confounder = any(c in text.lower() for c in CONFOUNDER)
    assert negated_cause or confounder, f"no causal caveat found: {text!r}"


@points(0)  # flag only
def test_ex15_report_length_flag(ns):
    n = len(_sentences(ns.report_paragraph))
    assert 3 <= n <= 5, f"report_paragraph has {n} sentences, asked for 3-5"
