# Discussion 1: grading notes

Tests: [`test_discussion1.py`](test_discussion1.py). Status: **graded and released**. Students
received their scores from this run.

## What was graded

Nine tests, one per variable the exercises ask for, each worth 100/9 points. Variable names must
match exactly.

| Ex | Variable | What it checks |
|---|---|---|
| 1 | `both` | a string containing both 5 and 17 (either order), built with an f-string that reads variables. `f"x = {5}, Y = {17}"` scores 0. |
| 2 | `x_fixed` | `[1, 2, 3, 4, 5]` |
| 2 | (flag, 0 points) | `x_fixed` uses `np.arange`. A hard-coded `np.array([1, 2, 3, 4, 5])` isn't penalized, because the exercise doesn't require `np.arange`. |
| 3 | `seq2` | `[2, 6, 10, 14, 18, 22, 26]` |
| 4 | `a`, `b`, `c`, `d`, `e` | `x - y`, `y - x`, `x * y`, `x ** y`, `y ** x` with `x = 7` and `y = np.arange(0, 6)` ("0 to 5" read as inclusive) |
| 5 | `cars["dist_m"]` | `dist` converted from feet to meters. Dividing by 3.281 and multiplying by 0.3048 both pass (`rtol=1e-3`). |

## Open questions

### 1. Propagation: one wrong variable fails every test that depends on it

Each test compares the student's value with a fixed expected value. So a mistake in an input
variable fails **every** test built from it, even when the later work is right. This was the
most common student complaint.

The clearest case is Exercise 4. All five tests use `y`:

- If a student writes `y = np.arange(0, 5)` (5 values instead of 6), all five of `a`–`e` fail on
  shape, even though the operations themselves are correct. That's 5 × 100/9 ≈ **55.6 points**
  for one mistake.
- In the graded run, 15 of 122 students failed all five Exercise 4 tests. 10 of those were shape
  mismatches (the `np.arange` stop value), and 5 never defined the variables. Only 1 student
  failed some but not all of them.

**Decision for this week: not changed.** A wrong variable is a real mistake, and the scores
stand as graded. It's recorded here as an open question for future weeks.

Possible approaches, if it comes up again:

- **Grade against the student's own inputs.** For example, check `a == x - y` using the
  student's own `x` and `y`, and grade `y` once in its own test. One mistake then costs one test.
  The downside: wrong inputs could combine into right-looking outputs, and every test needs to
  know which inputs feed it.
- **Partial credit for consistency.** Full credit for the right value, partial credit for a
  value that's consistent with the student's own inputs.
- **Cap the loss.** Group dependent tests so that one upstream mistake costs at most a fixed share.
- **Leave as is,** and make the dependency clear in the assignment text, e.g. "y is used in all
  of Exercise 4; check it before continuing."

The same question applies to later weeks. In Discussion 4, Ex 13 depends on Part 1's
`b0` / `b1`, and the Ex 14 values depend on `country_near_70` (see
[`discussion-4/README.md`](../discussion-4/README.md)).
