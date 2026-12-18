# Discussion 4: grading notes

Tests: [`test_discussion4.py`](test_discussion4.py). Status: **final**.

## What's graded now

Exercises 6–14 are autograded. Each is worth 10 points, split evenly among its tests, so
**this week's autograded total is 90**, not 100.

**Ex 15 (report paragraph) is an exception.** It can't be autograded, so it isn't in the test
file. It was graded manually, and the result is recorded only in `results/ex15_manual.csv` (see
[Ex 15](#ex-15-report-paragraph-graded-manually)). The autograder assumes every exercise can be
autograded, and has no manual-grading workflow; this week is a one-off.

The Part 3 rows are in the [Part 3](#part-3-exercises-1315) section.

| Ex  | What it checks                                        | How                                                    |
| --- | ----------------------------------------------------- | ------------------------------------------------------ |
| 6   | `n_total`, `n_complete`, `n_dropped`                  | value                                                  |
| 7   | scatter of `gdp_per_cap` (x) vs `happiness_score` (y) | source only (see below)                                |
| 8   | `model2`, `b0_gdp`, `b1_gdp`                          | value, `rtol=1e-3`                                     |
| 9   | `coef_sentence_gdp`                                   | "associated with" + "on average" + slope within 5%     |
| 10  | scatter of `log_gdp` (x) vs `happiness_score` (y)     | source only (see below)                                |
| 11  | `model3`, `b0_log`, `b1_log`                          | value, `rtol=1e-3`                                     |
| 12  | `coef_sentence_log`                                   | same as Ex 9, plus "tenfold" / "ten times" / "10x" / … |

Expected values are recomputed from `world_happiness.csv` when the test file is imported.

## Design decisions

### 1. Plotting exercises (Ex 7, Ex 10)

The autograder can't see figures, so these tests read the student's code. A test passes if the file
contains a scatter-style call whose **x** argument mentions the right column and whose **y** argument
mentions `happiness_score`.

- **Calls that count:** `plt.scatter`, `ax.scatter`, `df.plot.scatter`, `df.plot(kind="scatter")`,
  and `sns.scatterplot` / `regplot` / `relplot` / `lmplot`.
- **Finding x and y:** the `x=` / `y=` keyword if given, otherwise the 1st / 2nd positional
  argument. A variable is followed one assignment back, so `x = happiness["log_gdp"]` followed by
  `plt.scatter(x, y)` works.
- **Ex 7:** x must mention `gdp_per_cap` and must not mention `log`.
- **Ex 10:** x must mention both `log` and `gdp`, so `log_gdp` and `np.log10(happiness["gdp_per_cap"])`
  both pass.
- **Swapped axes** fail, with an "axes swapped" message.

### 2. `n_complete` (Ex 6)

On this dataset the value can't tell the right method from a common wrong one:

- right: `len(happiness.dropna(subset=["happiness_score", "life_expectancy"]))` → 155
- wrong: `happiness["happiness_score"].notna().sum()` → also 155. Every row that is missing
  `life_expectancy` is also missing `happiness_score`.

`n_complete` and `n_dropped` are checked by value only, so any method that gives the right number
passes.

### 3. Smaller choices

- **Coefficient tolerance:** `rtol=1e-3`, so values copied from the summary table pass.
- **Accepted models:** any fitted model with the right slope and 151 observations, including
  `sm.OLS` on dropna'd data (its slope may be named `x1`).
- **Sentence slope tolerance:** within 5%. For Ex 9 the slope is about 0.0000413, so `0.000041`
  and `4.13e-05` pass, and a slope rounded to `0.000` fails.
- **F-strings:** not required for the sentences.

## Part 3 (Exercises 13–15)

Ex 13 has one right answer. Ex 14 is open-ended, because the student chooses a country, so its
tests grade what can be checked mechanically: the values for the chosen country. Ex 15 is a
written paragraph, so it was graded manually.

| Ex  | Tests (points)                                                               | How                                                                          |
| --- | ---------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| 13  | `pred_70`, `pred_80` (5 each)                                                | value of `b0 + b1 * 70` / `* 80` from the life expectancy model, `rtol=1e-3` |
| 14  | `actual_happiness`, `residual_70` (5 each); `country_near_70` (0, flag only) | country exists; the other two are graded on value for that country (below)   |
| 15  | not autograded (10 points, manual)                                           | rubric below; recorded in `results/ex15_manual.csv` only                     |

### Ex 13: predictions

The expected values come from the correct model, so a student whose Part 1 `b0` / `b1` are wrong
also loses Ex 13. Part 1 isn't graded, so this is the only place those mistakes cost points.

### Ex 14: a country near 70, its happiness, the residual

**"Close to 70" is vague, so closeness isn't graded.** Once the student has picked a country,
the other two answers have exactly one correct value, so those values are what's graded:

1. **`country_near_70` (0 points, flag only):** the country exists in the dataset, with both
   `happiness_score` and `life_expectancy` (without both, it has no residual). Its life
   expectancy can be anything. Matching ignores case and surrounding spaces, so `"nepal "` is OK.
   Naming a real country isn't worth points by itself, but the other two tests depend on it,
   so the flag explains why they failed.
2. **`actual_happiness`:** equals that country's `happiness_score` (`rtol=1e-3`).
3. **`residual_70`:** equals that country's residual, within ±0.005. **Only the value is graded,
   not how it was computed.** Because the prompt is ambiguous, either of two values counts as correct:
   - **own:** `actual - (b0 + b1 * <the country's life expectancy>)`. This is the solution's value,
     and the textbook residual.
   - **at 70:** `actual - pred_70`. This is how the prompt reads ("How far off was the prediction?").

   Predicted minus actual (the wrong sign) fails.

Some candidates near 70, for reference:

| country              | life exp. | happiness | residual (own) | residual (at 70) |
| -------------------- | --------- | --------- | -------------- | ---------------- |
| Syrian Arab Republic | 69.904    | 3.006     | −2.154         | −2.164           |
| Nepal                | 69.887    | 4.514     | −0.644         | −0.656           |
| Bhutan               | 69.817    | 5.253     | 0.102          | 0.083            |
| Iraq                 | 69.672    | 4.677     | −0.458         | −0.493           |
| Trinidad and Tobago  | 70.556    | 6.168     | 0.940          | 0.998            |

### Ex 15: report paragraph (graded manually)

**What the run produces.**

- `canvas_import.csv`: the autograded score, **out of 90**. It doesn't include Ex 15. Six scores
  were raised by hand to undo propagated mistakes (see `results/propagation_rescore.txt`).
- `report.csv`: the unmodified autograder output.
- `results/ex15_manual.csv`: the manual Ex 15 grades (`ID, ex15_manual, ex15_notes`, out of 10).
- `results/propagation_rescore.txt`: the students rescored for propagation, with original and
  rescored scores and a feedback comment for each.

**Rubric (10 points).** These are the four requirements the prompt lists, 2.5 points each:

| Item             | Full credit (2.5)                                                                                                       | Half (1.25)                                           | None                         |
| ---------------- | ----------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------- | ---------------------------- |
| A. Correlation   | direction (positive) **and** strength (strong, or moderately strong) **and** r ≈ 0.74                                   | one or two of the three                               | missing, or wrong direction  |
| B. Coefficient   | interprets the slope as ≈ 0.105 happiness points per year of life expectancy                                            | slope given but not interpreted, or wrong units       | missing                      |
| C. Phrases       | both "associated with" and "on average"                                                                                 | only one                                              | neither                      |
| D. Causal caveat | explains why we can't say life expectancy _causes_ happiness (observational data, a third factor, reverse causation, …) | says "correlation isn't causation" without saying why | missing, or claims causation |

The 3–5 sentence length isn't scored. A missing or undefined `report_paragraph` scores 0.
