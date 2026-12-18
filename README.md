# py-autograder

Grades weekly Python discussion assignments (Colab notebooks downloaded as `.py`) and produces a
CSV that imports straight into the Canvas gradebook.

Each week has its own **pytest test file**. For every submission, the autograder runs the student's
file, then runs that week's tests against the variables the file left in memory. Passing tests are
added up into a score.

## Setup

Requires Python 3.11+ (developed on 3.12).

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

`pandas` is pinned below 3.0 to match what Colab runs.

A venv can't be moved: its scripts hard-code the folder path. If you move or rename the project
folder, `.venv/bin/pytest` fails with `bad interpreter`. Recreate it in place:

```bash
/opt/homebrew/bin/python3.12 -m venv --clear .venv   # use a system python, not .venv's own
.venv/bin/pip install -r requirements.txt
```

## Grading a week

1. Create a week folder, e.g. `discussion-2/`, containing:
   - `submissions/`: the files from Canvas (*Assignment → Download Submissions*), unzipped as is
   - `solution.py`: a correct, fully solved copy of the notebook
   - `test_discussion2.py`: the week's tests (see below)
   - any data files the notebook reads, e.g. `world_happiness.csv` (see below)
   - optionally `README.md`: grading notes for the week (what each test checks, open questions,
     decisions). See [`discussion-1/README.md`](discussion-1/README.md) and
     [`discussion-4/README.md`](discussion-4/README.md).
2. From the project root, run:
   ```bash
   .venv/bin/python -m autograde discussion-2
   ```
3. Review `discussion-2/results/report.csv`.
4. Upload `discussion-2/results/canvas_import.csv` in Canvas: *Grades → Import*. Check the preview,
   then click *Save Changes*.

What the run does:

- **Anonymizes submissions.** Canvas names files `<name>[_LATE]_<canvas id>_<submission id>_<file>`.
  Each one is renamed to `<canvas id>.py`. If a student submitted more than once, only the newest
  file is kept and older ones are **deleted**.
- **Validates the tests.** The tests are run against `solution.py` first. If any test fails there,
  or the points don't add up, grading stops before any student is scored.
- **Grades each submission in sequence**, each in a fresh process.
- **Writes the results:**
  - `canvas_import.csv`: `Student,ID,SIS User ID,SIS Login ID,Section,<assignment>`. Only `ID`
    (the Canvas user ID) and the score are filled in. Canvas requires the other header columns
    but matches students by `ID` alone.
  - `report.csv`: one row per Canvas ID, with the score, `ok` / `FAIL: <reason>` for each test,
    and any statements in the student's file that raised errors.

To debug a single submission with full pytest output:

```bash
.venv/bin/pytest discussion-2/test_discussion2.py --submission discussion-2/submissions/123456.py
```

Add `-s` and put a `breakpoint()` in a test to inspect the student's variables interactively.

## Writing a week's test file

There must be exactly one `test_*.py` per week folder. It is an ordinary pytest file plus two
required constants:

```python
import numpy as np
from autograde import assert_matches, points

CANVAS_COLUMN = "Discussion Assignment 2 (3317196)"  # exact header from the Canvas gradebook
POINTS_POSSIBLE = 100                                # the @points values must add up to this

@points(50)
def test_ex1_seq(ns):
    assert_matches(ns.seq, np.arange(2, 28, 4))

@points(50)
def test_ex2_label(ns, src):
    assert ns.label == "x = 5"
    assert not src.hardcoded_fields("label"), "f-string must use variables"

@points(0)  # 0 points: shows up in report.csv as a flag, doesn't change the score
def test_ex1_uses_arange(src):
    assert "numpy.arange" in src.calls("seq")
```

### Fixtures

| Fixture | What it is |
|---|---|
| `ns` | The student's global variables after their file ran. `ns.foo` returns a deep copy of `foo`; if `foo` was never defined, the test fails with a clear message. |
| `src` | The student's code, for checking *how* something was computed (see `autograde/source.py`). |
| `exec_errors` | Statements that raised while running the file: `[{"line": ..., "error": ...}]`. |

`src` methods:

| Method | Example result |
|---|---|
| `src.code_of("x_fixed")` | `"np.arange(1, 6)"`: right-hand side of the last top-level assignment |
| `src.calls("x_fixed")` | `{"numpy.arange"}`: functions called, with import aliases resolved |
| `src.fstring_fields("both")` | `["x", "Y"]`: the code inside each `{...}`, or `None` if not an f-string |
| `src.hardcoded_fields("both")` | `["5", "17"]`: f-string fields that use no variable |
| `src.call_sites()` | every call anywhere in the file (not just in assignments), as `CallSite` objects with `.func` (e.g. `"matplotlib.pyplot.scatter"`), `.code`, and `.arg(pos, kw)` |
| `src.scatter_calls()` | `[("happiness['gdp_per_cap'] happiness=pd.read_csv(...)", "happiness['happiness_score'] ...")]`: the (x, y) arguments of every scatter-style plot call |
| `src.expand(node, before)` | a node's source followed by `name=<rhs>` for each variable it reads, one level deep. `call_sites` and `scatter_calls` use it, so `x = df["gdp"]; plt.scatter(x, y)` still mentions `gdp`. |

### Helpers

All of these are importable from `autograde`.

| Helper | What it does |
|---|---|
| `points(n)` | sets how much a test is worth. Tests without it are worth 1. |
| `assert_matches(actual, expected, rtol=1e-7, atol=0)` | compares numbers, arrays, lists and pandas columns by shape and value. A list and a numpy array with the same numbers match. |
| `assert_text(value, name)` | `value` is a non-empty string |
| `assert_mentions(text, *phrases)` | each phrase appears, ignoring case. A tuple means any one of them will do: `("tenfold", "10x")`. |
| `assert_number_in(text, value, rtol=0.05, atol=0, what=...)` | some number written in `text` is close to `value`. Scientific notation like `4.13e-05` counts. |
| `numbers_in(text)` | every number in a string, as floats |
| `assert_fitted_model(model, expected, slope_name, rtol=1e-3)` | `model` is a fitted regression with the same slope and number of observations as `expected`. Accepts `smf.ols` and `sm.OLS`, whose slope may be named `x1`. |
| `assert_scatter(src, x=..., y=..., x_excludes=())` | the file draws a scatter plot whose x argument mentions every string in `x`, and none in `x_excludes`, and whose y argument mentions every string in `y`. Swapped axes fail with their own message. |

### Conventions

- **Exact variable names:** tests should check exact variable names as given in the assignment.
- **A test passes or fails as a whole.** If two requirements should be scored separately (e.g. the
  value and the method), write them as two tests.
- **Where helpers go:** put reusable helpers in `autograde/`, not in a week's test file. Keep only
  week-specific constants and expected values in the test file.
- **Compute expected values, don't hard-code them.** Recompute them from the week's data file
  next to the test, e.g. `pd.read_csv(Path(__file__).with_name("world_happiness.csv"))`.
- **Use 0-point flags** for things worth seeing in `report.csv` that shouldn't change the score,
  e.g. the method used, or an input that other tests depend on.
- **Dependent tests fail together.** If test B's expected value depends on variable A, a wrong A
  fails both. See [When manual intervention is needed](#when-manual-intervention-is-needed).

## How it works

```
python -m autograde <week>            autograde/__main__.py  (orchestrator; never runs student code)
 ├─ anonymize submissions/
 ├─ pytest <test file> --submission solution.py      ─┐
 ├─ pytest <test file> --submission <id>.py           │ one fresh process per file;
 ├─ ...                                               │ results come back as a JSON file
 └─ write results/canvas_import.csv + report.csv     ─┘
```

Inside each pytest process (`autograde/plugin.py`):

1. `pytest_configure` registers `@points` and patches `statsmodels`' `get_rdataset` so datasets
   download once into `.cache/datasets/`. It also stubs `google.colab` so
   `from google.colab import files` works (`files.upload()` returns `{}`). It imports matplotlib
   once up front, because its first import builds a font cache that would trip the statement
   timeout. It also forces the non-GUI `Agg` backend. Otherwise `plt.show()` opens a window and
   blocks, and on macOS the statement timeout can't interrupt it.
2. During collection, it reads `CANVAS_COLUMN` / `POINTS_POSSIBLE` and checks that the points add up.
3. The `ns` / `src` fixtures run the submission once per process (`autograde/execute.py`):
   - Each top-level statement runs in a shared namespace, like Colab's *Run all*.
   - A statement that raises is recorded and skipped; later statements still run, so only the
     work that depends on it is lost.
   - Each statement has a 10 s timeout; `input()` fails immediately; student output is discarded.
   - A `.ipynb` renamed to `.py` is detected, and its code cells are graded.
4. Test outcomes are written to a JSON file that the orchestrator reads.

The student's code runs with a throwaway temporary directory as its working directory. Every
non-code file in the week folder (anything but `.py` / `.ipynb`, e.g. `world_happiness.csv`) is
copied into it first, so `pd.read_csv("world_happiness.csv")` works as it did after the Colab upload.
This happens in the plugin, so it applies to manual `pytest --submission` runs too.

## When manual intervention is needed

The autograder's scores are a starting point, not always the final grade. Two kinds of problems
need a person to step in.

### Propagated mistakes

**By its nature, the autograder propagates mistakes and takes off points for each one.** It runs
the student's file top to bottom and compares each variable with a fixed expected value. So one
mistake early in the file fails every test that depends on it, even when the later work is right:

- **A wrong variable:** if `actual_happiness` is wrong, a `residual_70` computed correctly from it
  still fails, because it's compared with the residual for the correct value.
- **A failed statement:** if a statement raises an error, every variable it would have defined is
  missing, and every later statement that uses them fails too. The most damaging case is the data
  file not loading, e.g. read from an absolute path on the student's own computer. Then nearly every
  test fails.

The automatic run doesn't correct for this. To grade fairly, rescore affected students by hand:

1. **Find candidates** in `report.csv`:
   - many failed tests within one exercise or chain of exercises;
   - an error in `Notes` followed by many `NameError`s;
   - a low score next to code that looks mostly right.
2. **Take off points once,** for the test of the mistake itself.
3. **Credit the dependent tests:** re-check each one against the student's **own** upstream value,
   assuming that value were right, and credit it if it passes. For a file that failed to run
   (e.g. the data path), fix the cause in a copy of the submission and regrade the copy.
4. **Record the result** in the week's `results/` folder, e.g. `results/propagation_rescore.txt`
   with ID, original score and rescored score. `results/` isn't committed to git.

### Answers that aren't code

The autograder checks values and code. It can't judge written answers, such as an interpretation
or a paragraph explaining a result. Keyword checks aren't enough: text that contains the right
words and numbers but makes no sense still passes them.

Grade such questions manually, and leave them out of the test file. `POINTS_POSSIBLE` must cover
only the autograded tests. Record the manual scores in the week's `results/` folder (e.g. as extra
columns in `report.csv`, plus a separate copy, since a rerun rewrites `report.csv`). Document
the rubric in the week's `README.md`.

## Known limitations

- **Data files:** only relative paths work. A student who reads from an absolute path
  (`/content/drive/...`, `C:\Users\...`) fails to load the data.
- **Datasets loaded other ways:** only `statsmodels.datasets.get_rdataset` is cached. Other ways of
  loading datasets (`pd.read_csv(url)`, `seaborn.load_dataset`) hit the network for every
  submission until a similar patch is added in `autograde/execute.py`.
- **Plots are graded from source code only.** The autograder never looks at figures.
  `assert_scatter` checks the call's arguments by substring and follows variables only one level.
  It counts a plot call even if that statement raised an error.
- **Only the packages in `requirements.txt` are installed.** A student's `import seaborn` fails
  and that statement is skipped. Source checks still see their `sns.*` calls, but anything
  computed with seaborn is lost.
- **Not a security sandbox:** submissions run as your user, with your file and network access.
  Process isolation protects against crashes and infinite loops, not malicious code.
- **Unix only:** per-statement timeouts use `SIGALRM` (macOS/Linux).

## Privacy

Student data stays out of git (see `.gitignore`): `submissions/`, `results/`, `solution.py`, and
any Canvas gradebook exports. Submissions are renamed to Canvas IDs before grading, and outputs
contain only Canvas IDs and scores. Students' own code can still contain identifying information
(e.g. a name in a comment).
