# Data

`Admission_Predict.csv` is the 400-row version of the **Graduate Admissions** dataset by Mohan S Acharya on Kaggle.
`Admission_Predict_Ver1.1.csv` is the 500-row version from the same page: the same 400 rows plus 100 more. Notebook 06 uses
the extra 100 as rows the model has not seen.

https://www.kaggle.com/datasets/mohansacharya/graduate-admissions

| Column | Description |
|---|---|
| Serial No | row id |
| GRE Score | out of 340 |
| TOEFL Score | out of 120 |
| University Rating | 1-5 |
| SOP | Statement of Purpose strength, 1-5 |
| LOR | Letter of Recommendation strength, 1-5 |
| CGPA | undergrad GPA, out of 10 |
| Research | 1 = has research experience, 0 = none |
| Chance of Admit | 0 to 1 |

Heads up: a couple of the raw headers have trailing spaces (`LOR `, `Chance of Admit `). `src/utils.load_data()`
strips them and renames everything to snake_case.

Also worth knowing: "Chance of Admit" is a 0-1 score, not an actual admit/reject outcome, and the Kaggle page
doesn't say much about how it was collected. So I read the results as "what's associated with a higher admit
score", not as a guaranteed admissions formula.

Citation requested by the dataset author:
> Mohan S Acharya, Asfia Armaan, Aneeta S Antony: *A Comparison of Regression Models for Prediction of Graduate
> Admissions*, IEEE International Conference on Computational Intelligence in Data Science 2019.
