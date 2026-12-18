"""Helpers for writing a week's test file.

    from autograde import points, assert_matches

    @points(10)
    def test_seq2(ns):
        assert_matches(ns.seq2, [2, 6, 10, 14, 18, 22, 26])
"""

import re

import numpy as np
import pytest


def points(n):
    """Mark a test as worth `n` points."""
    return pytest.mark.points(n)


def assert_matches(actual, expected, rtol=1e-7, atol=0):
    """Numbers/arrays/lists/pandas columns equal in shape and value (within `rtol`/`atol`).
    A list and a numpy array with the same numbers match."""
    a, e = np.asarray(actual), np.asarray(expected)
    shown = " ".join(repr(actual).split())
    assert a.shape == e.shape, f"got {shown} (shape {a.shape}), expected shape {e.shape}"
    try:
        close = np.allclose(a, e, rtol=rtol, atol=atol)
    except TypeError:  # non-numeric values
        close = False
    assert close, f"got {shown}, expected {' '.join(repr(e).split())}"


# --- Written answers (sentences, paragraphs) -------------------------------------------

_NUMBER = re.compile(r"-?\d*\.?\d+(?:[eE][-+]?\d+)?")


def numbers_in(text):
    """Every number written in `text`, as floats: "r = 0.743, 4.13e-05" -> [0.743, 4.13e-05].
    Thousands separators are ignored ("1,000" -> 1000)."""
    return [float(n) for n in _NUMBER.findall(text.replace(",", ""))]


def assert_text(value, name="value"):
    """`value` is a non-empty string."""
    assert isinstance(value, str) and value.strip(), f"`{name}` should be a non-empty string, got {value!r}"


def assert_answered(value, name="value", placeholders=()):
    """`value` is a non-empty string that isn't one of the template's placeholders. Whitespace
    and case are ignored when comparing, so the template's own '\\nWrite your answer here.\\n'
    still counts as unanswered. This checks completion only, never content."""
    assert_text(value, name)
    norm = " ".join(value.split()).lower()
    left = [p for p in placeholders if " ".join(p.split()).lower() == norm]
    assert not left, f"`{name}` still holds the template text: {value.strip()!r}"


def assert_mentions(text, *phrases):
    """Each phrase appears in `text`, ignoring case. A tuple means any one of those will do:
        assert_mentions(s, "associated with", ("tenfold", "ten times", "10x"))"""
    lower = text.lower()
    for phrase in phrases:
        options = phrase if isinstance(phrase, tuple) else (phrase,)
        assert any(p.lower() in lower for p in options), \
            f"missing {' / '.join(map(repr, options))}: {text!r}"


def assert_number_in(text, value, rtol=0.05, atol=0, what="value"):
    """Some number written in `text` is within `rtol`/`atol` of `value`. Default 5% fits a
    slope rounded for a sentence (0.000041 for 4.132e-05) but not one rounded to 0."""
    assert any(np.isclose(n, value, rtol=rtol, atol=atol) for n in numbers_in(text)), \
        f"{what} {value:.4g} not found in {text!r}"


# --- Regression models -----------------------------------------------------------------

def assert_fitted_model(model, expected, slope_name, rtol=1e-3):
    """`model` is a fitted regression with the same slope and sample size as `expected`.
    Accepts smf.ols(...).fit() and sm.OLS(...).fit() on dropna'd data, whose slope may be
    named differently (e.g. "x1"); then the last parameter is taken as the slope."""
    params = getattr(model, "params", None)
    assert params is not None, f"should be a fitted regression (.fit()), got {type(model).__name__}"
    slope = params[slope_name] if slope_name in params.index else params.iloc[-1]
    assert_matches(slope, expected.params[slope_name], rtol=rtol)
    assert int(model.nobs) == int(expected.nobs), \
        f"fit on {int(model.nobs)} rows, expected {int(expected.nobs)}"


# --- Plots (checked from source; see Source.scatter_calls) -----------------------------

def assert_scatter(src, x, y, x_excludes=()):
    """The file draws a scatter plot whose x argument mentions every string in `x` (a str or
    tuple of str) and none in `x_excludes`, and whose y argument mentions every string in `y`.
    Swapped axes fail with their own message.
        assert_scatter(src, x="gdp_per_cap", y="happiness_score", x_excludes=("log",))"""
    xs = (x,) if isinstance(x, str) else tuple(x)
    ys = (y,) if isinstance(y, str) else tuple(y)

    def is_x(code):
        return all(s in code for s in xs) and not any(s in code for s in x_excludes)

    def is_y(code):
        return all(s in code for s in ys)

    calls = src.scatter_calls()
    if any(is_x(cx) and is_y(cy) for cx, cy in calls):
        return
    x_label, y_label = " + ".join(xs), " + ".join(ys)
    swapped = [cx for cx, cy in calls if is_x(cy) and is_y(cx)]
    assert not swapped, f"axes swapped: x should be {x_label} and y {y_label}, got x={swapped[0]!r}"
    assert False, f"no scatter plot with x={x_label} and y={y_label} found"
