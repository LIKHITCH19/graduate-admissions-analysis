# Graduate admissions from both sides: applicant chances and university tuition risk

Two connected pieces of analysis on graduate admissions.

**Part 1, the applicant side.** Which parts of a profile move an applicant's chance of admission, and by how much?
This started as my final project for DSCI 5180 (Introduction to Business Decision Process) at the University of North Texas,
done in Minitab. I rebuilt it in Python, tied every number back to the Minitab output, and then tested the model properly.

**Part 2, the university side.** International graduate enrollment in the US is falling. I built a model that sizes
how much tuition revenue each Texas public university has riding on international graduate students, what three
sourced decline scenarios would cost, and how many resident students it would take to make up the gap. I back-tested
it on UNT, where the drop has already happened and the numbers are public.

![UNT international graduate enrollment 2018 to 2023](images/rar_nonresident_grad_trend.png)

## Part 2: tuition revenue at risk

### The question

A provost or budget office at a Texas public university needs to know three things before fall numbers come in:
how many tuition dollars depend on international graduate students, what a realistic drop would cost, and what it
takes to replace that money. I answered those for 35 universities from public data.

### Data

| Source | What I used |
|---|---|
| IPEDS Fall Enrollment, 2018 to 2023 | Graduate headcount and "U.S. Nonresident" graduate headcount, full-time and part-time |
| IPEDS Institutional Characteristics, 2023-24 | Published graduate tuition and required fees, in-state and out-of-state |
| IPEDS Finance, FY2023 | Net tuition and fees revenue, for scale |
| UNT fact sheets, fall 2023 to fall 2025 | Enrollment and tuition after the drop (IPEDS stops at fall 2023 for now) |

Scope is Texas public four-year universities that offer graduate degrees, leaving out medical schools and health
science centers. Details and field definitions are in [`revenue_at_risk/data/README.md`](revenue_at_risk/data/README.md).

### What I found

**1. The exposure built up fast, and UNT built the most.**
Across the 35 universities, international graduate students went from 20,575 in fall 2020 to 38,024 in fall 2023, which is
26% of all graduate students. UNT went from 1,195 in 2018 to 7,520 in 2023, the largest count in Texas and 55% of its
graduate students.

**2. Between $380 million and $769 million of yearly tuition and fees sits on these students.**
The high figure assumes every one pays the published out-of-state rate. The low figure assumes every one pays the
in-state rate, because Texas lets nonresident teaching and research assistants and competitive scholarship holders pay
resident tuition. Public data cannot say where between the two a school sits, so I carry both through everything.

![exposure by university](images/rar_exposure_top10.png)

Five universities hold 74% of it: UT Dallas, UNT, UT Arlington, Texas A&M and UT Austin. Measured against total net
tuition revenue, UT Dallas (42% in the high case), UT Arlington (28%) and UNT (27%) are the most dependent.

**3. Three scenarios, each tied to a published figure.**

| Scenario | Decline | Students lost statewide | Tuition and fees at risk per year |
|---|---|---|---|
| Mild (IIE Fall 2026 Snapshot, graduate) | 15% | 5,704 | $57M to $115M |
| National master's (Open Doors 2025/26) | 22% | 8,365 | $84M to $169M |
| UNT-sized drop (UNT fall 2024 to fall 2025) | 45% | 17,111 | $171M to $346M |

**4. Replacing the revenue takes about two residents per lost international student.**
On published tuition and fees, the median university needs 2.0 full-time resident graduate students to bring in what
one nonresident pays (1.8 at UNT). A 22% drop at UNT would take roughly 2,900 extra resident graduate students to
cover in the high case.

**5. Back-test on UNT.**
UNT's fact sheets show non-resident students falling from 7,664 in fall 2024 to 4,961 in fall 2025, a loss of 2,703 (35%).
At UNT's published graduate rates those students represent **$24.6 million to $44.3 million** a year in tuition and fees.
For scale, UNT projected a $45 million structural deficit in February 2026, up from $31.2 million the previous August.
That deficit also reflects about $32 million less state formula funding and whatever the budget had already assumed,
so my figure is a size check on the tuition piece, not an explanation of the deficit. Sources for the reported figures are
in [`docs/assumptions_log.md`](docs/assumptions_log.md).

### What I would tell the budget office

- Track nonresident graduate headcount as its own line. At three Texas universities it carries more than a quarter of
  net tuition in the high case.
- Plan on the range, then narrow it. The gap between low and high is the share of international students on assistantships
  or scholarships, which the university knows and the public does not.
- Recruiting residents is a slow fix: it takes about two per lost student before counting state funding effects.

The one-page version is in [`docs/decision_memo.md`](docs/decision_memo.md).

### Deliverables

- [`revenue_at_risk/model.py`](revenue_at_risk/model.py): the model. Prints the headline numbers and writes the tables in `outputs/`.
- [`revenue_at_risk/excel/tuition_revenue_at_risk.xlsx`](revenue_at_risk/excel/tuition_revenue_at_risk.xlsx): the same model in Excel
  with live formulas. Pick a university and a scenario on the Inputs sheet. Inputs, data, workings and results are on separate sheets, and a
  Checks sheet compares the workbook with the Python output.
- [`revenue_at_risk/tableau/dashboard_data.csv`](revenue_at_risk/tableau/dashboard_data.csv): the results in one long file, shaped for a BI tool.
- [`docs/`](docs): decision memo, data dictionary, KPI definitions and the assumptions log.

## Part 1: what drives an applicant's chance

### Data

[Graduate Admissions dataset](https://www.kaggle.com/datasets/mohansacharya/graduate-admissions) from Kaggle: 400 applicants
with GRE, TOEFL, CGPA, SOP and LOR strength, university rating, research experience and a Chance of Admit between 0 and 1.
Chance of Admit is a score. It is not a record of who was admitted, and the dataset page does not say how it was produced,
so everything in Part 1 describes that score.

### Four questions from the course project

| # | Question | Method | Answer |
|---|---|---|---|
| 1 | How rare is a CGPA above 9.0? | Normal distribution | P = 0.2506, about 1 in 4 (28% in the actual data) |
| 2 | What is a realistic range for the average GRE? | 95% z interval | 313.43 to 319.69 |
| 3 | Is the average Chance of Admit at least 0.75? | One-sample t-test | Not rejected with 40 students (p = 0.168), rejected with all 400 (mean 0.724) |
| 4 | Do CGPA and GRE explain Chance of Admit, and which matters more? | Multiple regression | R-sq 78.1%, CGPA is the stronger of the two |

Question 3 is the one I learned the most from. The sample of 40 only had about a 30% chance of detecting a gap that size,
so "not significant" was a statement about the sample, not about the claim.

### Testing the model (notebook 06)

The course project stopped at a two-predictor regression. Notebook 06 asks whether that model holds up.

![driver ranking](images/m5_driver_ranking.png)

- **All seven predictors instead of two:** R-sq goes from 78.1% to 80.3%. On rows the model has not seen (10-fold
  cross-validation repeated 10 times) the typical error drops from 0.066 to 0.064. A real gain, but a small one.
- **CGPA is the top driver however I measure it:** standardized coefficient, robust t-value, and share of explained
  variation (26%). Holding the other six factors fixed, one CGPA point goes with about 12 points of Chance of Admit
  (95% interval 9 to 14). Second place depends on the method, so I do not claim an order below CGPA.
- **The simple model is enough.** A fractional logit model, which cannot predict outside 0 to 1, gives the same effect sizes
  and slightly worse predictions. A random forest predicts worse. Tests for curves and interactions find nothing.
- **Where it fails:** 19 of the 24 large over-predictions are in the first 100 rows of the file, and nothing in the data explains why.
  I would not use this model to give one applicant a number.

### What I corrected from my original report

1. I compared raw coefficients (0.16 vs 0.003) to say CGPA matters more. GRE and CGPA are on different scales, so that
   comparison does not work. The conclusion holds, now on standardized coefficients and t-values.
2. I wrote "no multicollinearity". VIF is 3.27 and the two predictors correlate at 0.83. That is moderate.
3. The z-value in Module 1 is 0.6727, not 0.6745. The probability was already right.
4. I never tested the model on unseen rows. Notebook 06 does.

## How I know the numbers are right

- `tests/test_minitab_tieout.py`: the Python results must match the original Minitab output, digit for digit.
- `tests/test_data_checks.py`: schema and range checks on every data file, and IPEDS against UNT's own fact sheet for fall 2023.
- `tests/test_revenue_model.py`: the UNT exposure worked by hand, scenario arithmetic, and the Excel workbook against the Python model.
- A GitHub Actions workflow runs the model, the tests and all six notebooks on every push.

## Limitations

- Part 2 uses published sticker rates. It does not know who holds an assistantship, who is in a higher-priced program, or how
  many credit hours each student takes. That is why it reports a range.
- IPEDS fall enrollment stops at fall 2023, the peak. Scenario declines are applied to that base.
- Net tuition revenue is FY2023 and covers all students, so the "share of net tuition" figures mix two years and are for scale only.
- Part-time students are assumed to take 12 credit hours a year. It is an input in the workbook.
- State formula funding also follows enrollment. It is not modelled here.
- Part 1's target is a score from a teaching dataset, and its residuals are skewed.

## Repo layout

- `notebooks/`: 01 to 05 are the course project, 06 is the validation work
- `revenue_at_risk/`: data, model, Excel workbook, charts script, BI export
- `docs/`: decision memo, data dictionary, KPI definitions, assumptions log
- `tests/`: the checks described above
- `minitab_output/`: original Minitab output
- `src/utils.py`: data loading and plot settings for the notebooks

## How to run

```bash
git clone https://github.com/LIKHITCH19/graduate-admissions-analysis.git
cd graduate-admissions-analysis
pip install -r requirements.txt

python revenue_at_risk/model.py        # Part 2 numbers
pytest                                 # all checks
jupyter notebook notebooks/            # Part 1
```

## Tools

Python (pandas, NumPy, SciPy, statsmodels, scikit-learn, matplotlib), Excel, pytest, pandera, GitHub Actions, Minitab (original analysis)
