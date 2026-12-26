# Data dictionary

## data/Admission_Predict.csv and data/Admission_Predict_Ver1.1.csv

Kaggle Graduate Admissions dataset (Mohan S Acharya). The first file has 400 rows, the second has the same 400 plus 100 more.
Column names after `src/utils.load_data()`:

| Column | Meaning | Range |
|---|---|---|
| serial_no | row id | 1 to 500 |
| gre | GRE score | 290 to 340 |
| toefl | TOEFL score | 92 to 120 |
| univ_rating | university rating | 1 to 5 |
| sop | statement of purpose strength | 1 to 5 |
| lor | letter of recommendation strength | 1 to 5 |
| cgpa | undergraduate GPA on a 10-point scale | 6.8 to 9.92 |
| research | research experience, 1 = yes | 0 or 1 |
| chance_of_admit | a score, not an admission decision | 0.34 to 0.97 |

## revenue_at_risk/data/ipeds_fall_enrollment_2018_2023.csv

One row per university per fall. Source: IPEDS Fall Enrollment, files EF2018A to EF2023A.

| Column | IPEDS field | Meaning |
|---|---|---|
| year | file year | fall of that year |
| unitid | UNITID | IPEDS institution id |
| all_total, all_nonres | EFTOTLT, EFNRALT where EFALEVEL = 1 | all students, and U.S. Nonresident among them |
| grad_total, grad_nonres | EFALEVEL = 12 | graduate students |
| ft_grad_total, ft_grad_nonres | EFALEVEL = 32 | full-time graduate students |
| pt_grad_total, pt_grad_nonres | EFALEVEL = 52 | part-time graduate students |

## revenue_at_risk/data/ipeds_institutions_tuition_2023_24.csv

One row per university. Source: IPEDS HD2023 (directory) and IC2023_AY (student charges, academic year 2023-24).

| Column | IPEDS field | Meaning |
|---|---|---|
| institution, city, system | INSTNM, CITY, F1SYSNAM | name, city, university system |
| carnegie_2021 | C21BASIC | Carnegie Classification 2021 basic code. 25 to 27 are medical and health institutions. |
| grad_instate_tuition | TUITION6 | in-state tuition, full-time graduate, academic year |
| grad_instate_fees | FEE6 | in-state required fees, full-time graduate |
| grad_instate_per_credit_hour | HRCHG6 | in-state per-credit-hour charge, part-time graduate |
| grad_outstate_tuition | TUITION7 | out-of-state tuition, full-time graduate, academic year |
| grad_outstate_fees | FEE7 | out-of-state required fees, full-time graduate |
| grad_outstate_per_credit_hour | HRCHG7 | out-of-state per-credit-hour charge, part-time graduate |

## revenue_at_risk/data/ipeds_finance_fy2023.csv

Source: IPEDS Finance, public institutions (GASB), file F2223_F1A, fiscal year 2023.

| Column | IPEDS field | Meaning |
|---|---|---|
| net_tuition_and_fees | F1B01 | tuition and fees after deducting discounts and allowances, all students |
| state_appropriations | F1B11 | state appropriations |
| total_revenues | F1B25 | total revenues and other additions |

## revenue_at_risk/data/unt_fact_sheets.csv

Typed from UNT's fall fact sheets. The source link for each year is in the last column.

| Column | Meaning |
|---|---|
| total_enrollment, undergraduate_total, graduate_total, master, doctoral | headcounts as printed |
| nonresident_alien_all_levels | "Non-Resident Alien" row of the ethnicity table, all levels together |
| grad_resident_per_semester_9hrs, grad_nonresident_per_semester_9hrs | graduate tuition and fees for one semester at 9 hours |
| total_budget | budgeted expenses for the fiscal year starting that fall |

## revenue_at_risk/data/scenarios.csv

The three decline scenarios, each with its basis and source link.
