# Data for the revenue-at-risk model

All public. Pulled on 25 December 2026.

| File | Source | Rows |
|---|---|---|
| `ipeds_fall_enrollment_2018_2023.csv` | IPEDS Fall Enrollment, EF2018A to EF2023A | 258 (43 institutions x 6 years) |
| `ipeds_institutions_tuition_2023_24.csv` | IPEDS HD2023 and IC2023_AY | 43 |
| `ipeds_finance_fy2023.csv` | IPEDS Finance F2223_F1A | 43 |
| `unt_fact_sheets.csv` | UNT fall fact sheets 2023, 2024, 2025 | 3 |
| `scenarios.csv` | decline scenarios with their sources | 3 |

IPEDS complete data files: https://nces.ed.gov/ipeds/datacenter/data/ (for example `EF2023A.zip`).
UNT fact sheets: https://institutionalresearch.unt.edu/fact-book/index.html

## How the IPEDS extracts were made

The national files hold every institution in the country. I kept Texas (`STABBR = TX`), public (`CONTROL = 1`), four-year
(`SECTOR = 1`) institutions that award a master's degree or higher (`HLOFFER >= 7`). That gives 43. The model then drops the
8 medical and health science institutions, leaving 35.

For 2018 to 2022 the zip files include a revised file (`_rv`), and that is the one used. 2023 has no revision yet.

`fetch_ipeds.py` in the folder above rebuilds the three extracts from nces.ed.gov, and `fetch_ipeds.py --check` compares a fresh
download with these files.

## Things to know

- Fall 2023 is the newest fall enrollment file. Fall 2024 was not on the IPEDS site when I pulled the data.
- "U.S. Nonresident" replaced the older label "Nonresident alien" in IPEDS. Same category.
- UT Austin and UT Dallas report required fees of 0 because their fees are folded into tuition.
- Finance data is fiscal year 2023 (September 2022 to August 2023), one year behind the enrollment base.

Field-by-field definitions are in [`docs/data_dictionary.md`](../../docs/data_dictionary.md).
