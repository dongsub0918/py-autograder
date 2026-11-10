# Discussion 4: grading notes

Tests: [`test_discussion4.py`](test_discussion4.py). Status: **draft**. Parts 2 and 3 are written,
but some decisions below are still open. Ex 14 and Ex 15 are a proposal that needs the
professor's sign-off (see [Part 3](#part-3-exercises-1315)).

## What's graded now

Parts 2 and 3 (Exercises 6–15). Each exercise is worth 10 points, split evenly among its tests.
The Part 3 rows are in the [Part 3](#part-3-exercises-1315) section.

| Ex | What it checks | How |
|---|---|---|
| 6 | `n_total`, `n_complete`, `n_dropped` | value |
| 7 | scatter of `gdp_per_cap` (x) vs `happiness_score` (y) | source only (see below) |
| 8 | `model2`, `b0_gdp`, `b1_gdp` | value, `rtol=1e-3` |
| 9 | `coef_sentence_gdp` | "associated with" + "on average" + slope within 5% |
| 10 | scatter of `log_gdp` (x) vs `happiness_score` (y) | source only (see below) |
| 11 | `model3`, `b0_log`, `b1_log` | value, `rtol=1e-3` |
| 12 | `coef_sentence_log` | same as Ex 9, plus "tenfold" / "ten times" / "10x" / … |

Expected values are recomputed from `world_happiness.csv` when the test file is imported.

## Open questions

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

Things to decide:

- [ ] **Should swapped axes fail, or get partial credit?** The exercise says which variable goes on
  the x-axis, and the current test enforces it.
- [ ] **`plt.plot(x, y, "o")` doesn't count.** It draws the same scatter. Should we accept it?
- [ ] **The call isn't required to run.** A call that raised an error (e.g. `import seaborn` failed)
  still passes, because the check is on source code. Should a plot only count if its statement
  ran without error? That would need the executor's failure list (`exec_errors`) matched to the
  statement.
- [ ] **Axis labels and titles aren't checked.** Should they be?
- [ ] **The "mentions" check is substring-based.** A student who stores the column in a variable
  named oddly, more than one assignment away, fails, e.g. `a = "gdp_per_cap"; col = a; df.plot(x=col, ...)`.
  We should review a sample of real submissions before trusting it.

### 2. `n_complete` (Ex 6)

On this dataset the value can't tell the right method from a common wrong one:

- right: `len(happiness.dropna(subset=["happiness_score", "life_expectancy"]))` → 155
- wrong: `happiness["happiness_score"].notna().sum()` → also 155. Every row that is missing
  `life_expectancy` is also missing `happiness_score`.

Goal: only students who dropped rows missing **both** `happiness_score` and `life_expectancy`
should get credit.

Proposed approach: keep the value check and add a source check that the `n_complete` computation
mentions both column names. Things to decide:

- [ ] **One combined test, or two?** Value + method together is all-or-nothing. As two tests,
  the right number with the wrong method gets partial credit.
- [ ] **How far to follow variables.** A common pattern is
  `complete = happiness.dropna(subset=[...])`, then `n_complete = len(complete)`. That needs one level
  of following, like `src.calls` does. `src.code_of` doesn't follow today, so this needs a small
  helper, e.g. `src.code_of(name, follow=1)`.
- [ ] **What to accept:** `dropna(subset=[...])`, `df[[a, b]].dropna()`,
  `(df[a].notna() & df[b].notna()).sum()`, or `happiness.dropna()` on all columns (wrong here: it
  gives a smaller number, so the value check already fails it).
- [ ] **`n_dropped`:** should it get the same method check, or is
  `n_total - n_complete` enough? Right now it's only checked by value.

### 3. Smaller choices to confirm

- [ ] **Coefficient tolerance:** `rtol=1e-3`, so values copied from the summary table pass.
  Alternatively, require `model.params[...]` exactly.
- [ ] **Accepted models:** any fitted model with the right slope and 151 observations, so
  `sm.OLS` on dropna'd data also passes (its slope may be named `x1` instead of `gdp_per_cap`).
- [ ] **Sentence slope tolerance:** the slope has to be within 5%. For Ex 9 the slope is about
  0.0000413, so `0.000041` and `4.13e-05` pass, and `0.000` fails. Is failing the rounded-to-zero
  case what we want? It's the scaling problem the exercise is pointing out.
- [ ] **F-strings:** the sentences aren't required to be f-strings. Discussion 1 required one
  for `both`. Should we here?

## Part 3 (Exercises 13–15)

Ex 13 has one right answer. Ex 14 and Ex 15 are open-ended: a student chooses a country, or
writes their own paragraph. The tests below are a **proposal**. They grade what *can* be checked
mechanically (consistency, required numbers, required phrases), and they don't judge writing
quality. **Everything marked ☐ needs the professor's decision.**

| Ex | Tests (points) | How |
|---|---|---|
| 13 | `pred_70`, `pred_80` (5 each) | value of `b0 + b1 * 70` / `* 80` from the life expectancy model, `rtol=1e-3` |
| 14 | `actual_happiness`, `residual_70` (5 each); `country_near_70` (0, flag only) | country exists; the other two are graded on value for that country (below) |
| 15 | phrases, numbers, causal caveat (3⅓ each); length (0, flag only) | keyword checks (below) |

### Ex 13: predictions

There's nothing to decide here. The expected values come from the correct model, so a student
whose Part 1 `b0` / `b1` are wrong also loses Ex 13. Part 1 isn't graded, so this is the only
place those mistakes cost points.

- ☐ Is that cascade OK? The alternative is to check `pred_70 == b0 + b1 * 70` using the
  student's **own** `b0` and `b1`. That gives credit for the method even if the coefficients are wrong.

### Ex 14: a country near 70, its happiness, the residual

Current proposal: **"close to 70" is vague, so closeness isn't graded.** Once the student has
picked a country, the other two answers have exactly one correct value, so those values are
what's graded:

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

| country | life exp. | happiness | residual (own) | residual (at 70) |
|---|---|---|---|---|
| Syrian Arab Republic | 69.904 | 3.006 | −2.154 | −2.164 |
| Nepal | 69.887 | 4.514 | −0.644 | −0.656 |
| Bhutan | 69.817 | 5.253 | 0.102 | 0.083 |
| Iraq | 69.672 | 4.677 | −0.458 | −0.493 |
| Trinidad and Tobago | 70.556 | 6.168 | 0.940 | 0.998 |

To decide:

- ☐ **Dropping the closeness check:** this is the current proposal. An alternative is a window
  (1 year → 9 countries, 2 years → 22), or requiring the nearest country (Syria).
- ☐ **Should `actual - pred_70` still count without a closeness rule?** A residual compares a
  country's actual value with the model's prediction **for that same country**, i.e. at its own
  life expectancy. `pred_70` is the prediction for a country at exactly 70.
  - **Near 70 it's harmless.** For Bhutan (69.8), the prediction at its own life expectancy and
    `pred_70` are almost the same number, so both readings give about 0.1.
  - **Far from 70 they diverge.** Japan (83.8, happiness 5.987):

    | | prediction used | actual − prediction |
    |---|---|---|
    | own (true residual) | 6.625, at 83.8 | **−0.638** (less happy than the model predicts for Japan) |
    | at 70 | 5.170, at 70 | **0.817** (compares Japan with a prediction for a 70-year country) |

  The two readings even disagree in sign. The 0.817 answer is conceptually wrong but would get
  full credit today. Options:
  - accept both values always (current);
  - accept only "own" (the true residual);
  - accept the `pred_70` value only when the country is near 70, which brings back a closeness
    rule for this one test.
- ☐ **Cascade:** both values are computed from the chosen country. A misspelled country (e.g. `"Butan"`)
  fails **both** scored tests, even if the numbers are Bhutan's. Options:
  - fall back to the student's own `actual_happiness` for the residual check;
  - use the nearest valid country name (fuzzy match);
  - accept the cascade.
- ☐ **Rows with missing data:** a country in the dataset that is missing either value (e.g. Andorra, no
  `happiness_score`) has no residual, so both scored tests fail. OK?

### Ex 15: report paragraph

The paragraph can't be fully graded automatically, but its required **contents** can be. The
proposal splits it into three scored tests and a flag:

1. **Phrases:** contains "associated with" and "on average".
2. **Numbers:** contains r within ±0.01 (0.74 and 0.743 both pass) and the slope b1 within 5%.
3. **Causal caveat:** passes if either of these is true:
   - **(a)** some sentence mentions causation (`caus…`: cause/causes/causal/causation) **and**
     contains a negation (not, cannot, can't, doesn't, no, never, without, …). That way,
     "Life expectancy causes happiness" fails, and "we cannot say that life expectancy causes
     happiness" passes.
   - **(b)** it mentions a confounder ("confound", "third factor", "third variable", "lurking",
     "other factor", "other variable").
4. **Length (0 points, flag):** 3–5 sentences. A sentence ends at `.`, `!` or `?` followed by a space, so
   decimals like 0.743 aren't split. Abbreviations like "e.g. " are miscounted, so it's only a flag.

What this **can't** catch:
- a paragraph that has the right keywords but says something wrong ("…negatively correlated (r = 0.743)…");
- a caveat that only uses the keywords ("this does not cause problems");
- a good caveat worded differently, e.g. "observational data only shows a relationship", which
  doesn't mention causation and doesn't name a confounder.

To decide:

- ☐ **Keyword grading alone, or keywords plus a manual pass?** The autograder could also write
  every `report_paragraph` (by Canvas ID) to a review file. Someone would read them and adjust
  scores in Canvas. That needs a small addition to `__main__.py`.
- ☐ **Points for Ex 15:** should a paragraph be worth more than the other exercises (currently 10, the same)?
- ☐ **Direction and strength words:** require "positive" and "strong"? The template asks for them,
  but "strongly" vs "moderately" at r = 0.743 is a judgment call. Accept both?
- ☐ **Caveat wording:** accept other caveat phrasings, like "observational", "not experimental" or
  "reverse"? Each one we add also widens the loophole.
- ☐ **Length:** should 3–5 sentences be scored, or stay a flag?
