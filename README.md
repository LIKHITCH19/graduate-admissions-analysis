# What actually drives graduate admission chances?

A statistics project on 400 grad school applicants: GRE, TOEFL, CGPA, research experience and their
Chance of Admit. It started as my final project for **DSCI 5180 – Introduction to Business Decision Process**
(master's program, University of North Texas), where I did the analysis in Minitab. For this repo I rebuilt it in Python, checked every
number against the original Minitab output, and fixed a couple of things I got wrong the first time.

![CGPA vs Chance of Admit](images/eda_cgpa_vs_admit.png)

## The problem

Students applying to master's programs spend a lot of time and money on their profile: GRE prep, retakes,
research, SOP rewrites. Advisors and admissions consultants face the same question from the other side:
**which parts of a profile actually matter, and by how much?**

I broke that into four smaller business questions, each answered with a different technique from the course:

| # | Question | Method |
|---|---|---|
| 1 | How rare is a CGPA above 9.0 in the applicant pool? | Normal distribution |
| 2 | What's a realistic range for the average applicant's GRE? | 95% confidence interval (z) |
| 3 | A counselor says the average Chance of Admit is at least 0.75. Is that true? | One-sample t-test |
| 4 | How do CGPA and GRE together affect admission chances, and which matters more? | Multiple linear regression |

## Data

[Graduate Admissions dataset](https://www.kaggle.com/datasets/mohansacharya/graduate-admissions) from Kaggle
(`Admission_Predict.csv`, 400 rows, 9 columns, no missing values). More detail in [`data/README.md`](data/README.md).

## Key findings

**1. About 1 in 4 applicants have a CGPA above 9.0.**
With CGPA ~ Normal(8.63, 0.55), P(CGPA > 9.0) = **0.2506**. In the actual data it's 28%, so the real distribution
has a slightly heavier top end, but either way 9+ puts a student in roughly the top quarter.

**2. The average applicant's GRE is somewhere between 313 and 320.**
95% CI from a sample of 50: **(313.43, 319.69)**. The full-dataset mean (316.8) falls right in the middle.

**3. The "75% average chance" claim couldn't be rejected with 40 students, but it doesn't hold up with 400.**
With the original sample (n = 40): t = -0.973, p = 0.168, so we fail to reject H₀. But that test had only ~30% power.
With all 400 applicants, the mean is 0.724 and p < 0.001, so the claim is rejected.
Lesson: *"not significant" doesn't mean "true"*. Check the sample size before trusting a claim.

**4. CGPA matters about 2.7x more than GRE.**

```
Chance of Admit = -1.618 + 0.003051 × GRE + 0.1599 × CGPA        R² = 78.1%
```

![standardized coefficients](images/m4_standardized_coefs.png)

- +1 CGPA point → about **+16 percentage points** Chance of Admit
- +10 GRE points → about **+3 percentage points**
- Raising CGPA from 8.5 to 9.0 is worth about the same as **~26 extra GRE points**

## What this means for the business

- **Advisors / consultants:** CGPA should be the first thing to look at when assessing a profile. It explains
  more than GRE and is also the hardest to change late in the process, so it's the best early signal.
- **Students:** once a GRE is in a reasonable range (~315+ for this pool), a retake buys relatively little.
  Time is often better spent on the parts of the application that are still open.
- **Anyone running surveys or making claims about averages:** a small sample can easily miss a real difference.
  For the counselor's claim, ~190+ responses would be needed to test it properly.

## What I changed from the original report

When I revisited the project I found a few things worth correcting:

1. **Comparing raw coefficients to decide importance.** In the report I said CGPA matters more because 0.16 > 0.003.
   The conclusion is right, but the reasoning isn't, because GRE and CGPA are on different scales. The notebook now uses
   t-values and standardized coefficients.
2. **"No multicollinearity."** VIF is 3.27, and GRE and CGPA are correlated at 0.83. That's moderate, not none.
   It's still under the usual cutoff of 5, so the model is OK to interpret.
3. **The z-value in Module 1** was written as 0.6745 but is actually 0.6727. The probability was already correct.
4. **Added residual diagnostics.** 22 of the 25 large residuals are negative, so the model is over-optimistic for
   a group of lower-chance applicants.

## Limitations

- Chance of Admit is a 0-1 score, not a real admit/reject outcome, and a linear model can predict slightly above 1
  (it does for 2 applicants).
- Residuals are skewed and not constant-variance (Breusch-Pagan p < 0.001), so treat p-values as approximate.
  With n = 400 and effects this strong, the conclusions don't change.
- The samples used in Modules 2 and 3 in the original report weren't saved, so the notebooks use the summary
  stats from the report and add a reproducible re-sample (seeded) next to them.
- The regression only uses two predictors, as the assignment asked. SOP, LOR and research probably explain
  some of those large residuals.

## Repo structure

```
├── data/
│   └── Admission_Predict.csv
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_module1_normal_distribution.ipynb
│   ├── 03_module2_confidence_interval.ipynb
│   ├── 04_module3_hypothesis_test.ipynb
│   └── 05_module4_regression.ipynb
├── minitab_output/      # original Minitab session output, for cross-checking
├── src/utils.py         # data loading + plot style
├── images/              # charts used in this README
└── requirements.txt
```

## How to run

```bash
git clone https://github.com/LIKHITCH19/graduate-admissions-analysis.git
cd graduate-admissions-analysis
pip install -r requirements.txt
jupyter notebook notebooks/
```

Run the notebooks in order. Each one is self-contained, but 01 gives useful context for the rest.

## Tools

Python (pandas, NumPy, SciPy, statsmodels, matplotlib), Jupyter, Minitab (original analysis)

---

Likhit Vardhan Chiliveri · University of North Texas
