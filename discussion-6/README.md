# Discussion 6: grading notes

Tests: [`test_discussion6.py`](test_discussion6.py). Solution: `solution.py` (not committed).
Manual grades: `manual/grades.csv` (not committed).

The notebook (`w5_discussion5_regression_audit.py`) calls itself **Discussion 5** and asks students
to name it `Discussion5`. The Canvas column is **"Discussion w6 Assignment (3321595)"**, and this
folder is `discussion-6`.

## What the discussion is about

Students **audit regression analyses instead of building them.** The skill is checking whether
each claim follows from the model output or the data, and spotting what the output can't show.

- **Part 1 (lab, in pairs).** A model of King County house prices (`house_sales.csv`, 22,687 sales):
  `AdjSalePrice ~ SqFtTotLiving + SqFtLot + Bathrooms + Bedrooms + BldgGrade`. The textbook pasted
  this output into ChatGPT and got four claims back. Students judge each claim as `supported`,
  `overstated` (right numbers, but says more than the output can) or `wrong`, with a number as
  evidence. Then they check two of the claims more closely:
  - **Claim C:** lot size's p-value is 0.323. That means the coefficient isn't distinguishable from
    zero in this model, not that lot size is unrelated to price.
  - **Claim D:** dropping living area and bathrooms flips the bedrooms coefficient from about
    −$51,743 to about +$27,151. That's consistent with overlapping predictors, but it doesn't prove
    the agent's explanation.
- **Part 2 (homework).** Students give the same data to an AI assistant of their choice and score
  its answer: did it report n, notice the negative bedrooms coefficient, test its explanation, and
  raise location? They also compare its zip code advice with the chapter's. Then they ask it to
  predict a 100 sq ft house with a 50 sq ft lot. The model returns **−$35,669**, a negative price,
  because that house is far outside the data (smallest house 370 sq ft, smallest lot 494 sq ft).
- **Part 3 (homework).** Lung function (`PEFR`) against years of cotton-dust exposure
  (`LungDisease.csv`, 122 workers, slope −4.185 per year). The counts show **22 workers at exactly
  20 years** and 37% at 19–21 years, which the regression output can't reveal. Students discuss
  what that pile-up (e.g. retirement after 20 years) means for the slope.

## How it's graded

Ten units of 10 points each. Each unit's points are split among its tests.

| Unit | Graded by | What passes |
|---|---|---|
| Part 1 completion (1.1, 1.3, 1.4, 1.5) | autograder, 1 test | every Part 1 answer is filled in; **correctness isn't checked** |
| 1.2 verdicts, Claims A–D | manual reasoning (2 pts per claim) + autograder citation (0.5 per claim) | see rubric below; citation = the evidence contains a number |
| 2.1 `agent_transcript_1` | autograder | pasted, not the template text |
| 2.2 `scorecard_1` | autograder, 1 test per key (2 pts each) | each of the 5 keys is `True`/`False` |
| 2.3 `zipcode_comparison` | manual | see rubric |
| 2.4 `agent_prediction`, `agent_warned` | autograder (5 + 5) | a number / `True`-`False` |
| 2.5 `extrapolation_prediction` + `extrapolation_note` | autograder (5) + manual (5) | −35,669 ± 1 / see rubric |
| 3.1 `agent_transcript_2` | autograder | pasted, not the template text |
| 3.3 `n_at_20`, `frac_19_to_21` + `lung_verdict` | autograder (3.33 + 3.33) + manual (3.33) | 22 / 0.37 ± 0.005 / see rubric |
| 3.4 `closing` | manual | see rubric |

**No propagation.** Expected values are recomputed from the data, never from the student's Part 1
answers, so a Part 1 mistake can't cost points later.

**Numbers.** A comma typed inside a number makes a Python tuple (`-35,669` → `(-35, 669)`); tuples
and numeric strings like `'−$35,669.31'` are read as the number meant. Other near misses fail:
`frac_19_to_21` = 0.66 (19–21 divided by the rows shown, not the whole sample) and
`extrapolation_prediction` = −35,603 or −35,730 (hand-computed with rounded coefficients).

### Manual grading

Each manual item is **full, half or zero** credit, recorded in `manual/grades.csv`
(`ID, item, credit, note`). The tests read that file, so one autograder run writes both CSVs. Each
manual item is two tests worth half each: full passes both, half passes the first, zero fails both.
The note becomes the FAIL message in `report.csv`, so every deduction has its reason next to it.
Grading was generous:

- **Verdicts A–D.** Full if the reasoning is factually right, **whichever of `supported` /
  `overstated` was chosen** (A, B and C split the class, and both readings are defensible). Format
  slips get full credit: the dict form `{'verdict': ..., 'evidence': ...}`, hedges ("supported or
  overstated") and typos ("oerstated"). Half for a misquoted number, a vague fragment, or for D, a
  `supported` that treats the untested explanations as shown. A missing number costs only the 0.5
  citation test.
- **`zipcode_comparison`.** The agent's proposal, compared with the chapter's five ZipGroup
  buckets, plus what the alternative costs (79 coefficients; zip codes with four sales get noisy
  estimates). Half if the comparison or the sparse-zip-code point is missing.
- **`extrapolation_note`.** The equation evaluates any input without checking the training range,
  and the comparison of 100 / 50 with the minimums 370 / 494. Half if one is missing or wrong.
- **`lung_verdict`.** The four bullets (did the agent notice, what kind of explanation, why the
  regression output can't show it, direction of bias or a reasoned "can't tell"). Full for about
  three or more; half for two.
- **`closing`.** Two groups, an example from each, and which group was larger. Half if one part is
  missing.

Blank answers, or answers still holding the template text, get zero.

## Results

118 students graded (2 had resubmitted; the newest file was kept). The mean is **95.9/100**
(97.6 without the 2 blank templates), and 72 got full marks. Manual grading took points from 22
students. The most common losses:

| Test | Failed | Reason |
|---|---|---|
| evidence cites a number, A–D | 20–28 each | gave a reason but no number from the output |
| Part 1 completion | 9 | at least one Part 1 answer left blank (2 are the blank templates) |
| manual items | 2–9 each | see the notes in `report.csv` |
| `frac_19_to_21` | 7 | mostly 0.66 |
| `extrapolation_prediction` | 6 | blank, or a near miss |

## Notes

- **Part 1 completion is all or nothing.** One blank Part 1 answer costs the whole 10 points
  (e.g. 931218 and 997786 left only `needed_the_data` blank).
- **Regrading.** If a submission is replaced, regrade its manual items in `manual/grades.csv`
  before rerunning; a student with no rows fails those tests with "not manually graded yet".
- **`display()` errors in `Notes`.** The notebook calls `display()`, which only exists in Jupyter.
  Every submission records two harmless `NameError`s; they don't affect scores.
- **Late submissions.** 14 files are marked `LATE`. The autograder doesn't apply a late policy.
