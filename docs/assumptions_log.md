# Assumptions and sources log

Every assumption in the revenue-at-risk model, why I made it, and what it does to the answer.

## Assumptions

| # | Assumption | Why | Effect if wrong |
|---|---|---|---|
| 1 | IPEDS "U.S. Nonresident" graduate students are the international graduate students. | It is the IPEDS category for people who are not citizens or permanent residents and are in the US on a visa or temporary basis. | Small. It is the standard public proxy. |
| 2 | High case: every nonresident graduate student pays the published out-of-state full-time rate. | Upper bound. | Overstates revenue wherever students hold assistantships or scholarships. |
| 3 | Low case: every nonresident graduate student pays the in-state rate. | Texas lists waivers that let nonresident research and teaching assistants (TEC 54.212) and competitive scholarship holders (TEC 54.213) pay the resident rate. | Understates revenue for students without a waiver. |
| 4 | A part-time student takes 12 credit hours a year, billed at the per-credit-hour rate. | IPEDS does not report hours. 6 in fall and 6 in spring is half of a 9 to 12 hour full load across the year. | Limited: part-time students are 14% of the nonresident graduate total. It is an input on the workbook's Inputs sheet. |
| 5 | Fall 2023 is the base for all scenarios. | It is the latest fall enrollment file IPEDS has released. | Campuses that already lost students in 2024 and 2025 have less left to lose than the base shows. |
| 6 | A decline is applied evenly to full-time and part-time students and across programs. | No public data by program. | Understates the loss if higher-priced programs (business, engineering) lose more. |
| 7 | One lost student removes one year of that student's tuition and fees. | Keeps the model to a single year. | A lost new student is also lost for the rest of a two-year degree, so multi-year impact is larger. |
| 8 | Medical schools and health science centers are left out (Carnegie 2021 codes 25 to 27). | Professional program tuition does not follow the graduate rates used here. | Leaves out 8 institutions and 1,578 nonresident graduate students. |
| 9 | Net tuition and fees (FY2023) is used only for scale. | Latest finance file. It covers all students and is net of discounts, while exposure is gross and for fall 2023. | The percentage is a rough indicator, not a forecast of revenue share. |

## Scenario sources

| Scenario | Value | Source |
|---|---|---|
| Mild | 15% | IIE Fall 2026 Snapshot, 809 institutions, change at the graduate level, as reported by ICEF Monitor on 16 Nov 2026 |
| National master's | 22% | Open Doors 2026, international master's students in 2025/26, as reported by ICEF Monitor on 16 Nov 2026 |
| UNT-sized drop | 45% | UNT international graduate enrollment "from about 6,200 students in fall 2024 to just under 3,400 in fall 2025" (Texas Tribune, 20 Feb 2026, carried by KSAT) |

ICEF Monitor article: https://monitor.icef.com/2026/11/new-international-enrolments-in-us-fell-18-in-2025-26-new-data-says-trend-is-continuing

Texas Tribune article on KSAT: https://www.ksat.com/news/texas/2026/02/20/decline-in-international-students-at-unt-leads-to-45-million-budget-shortfall-likely-cuts/

## Reported UNT figures used for context

| Figure | Source |
|---|---|
| Projected structural deficit of $45 million for the current year | UNT President's letter "Forward Together: A Budget Update", 20 Feb 2026: https://www.unt.edu/announcements/2026/forward-together-a-budget-update.html |
| $32 million in lost state formula funding | Same letter |
| Gap had grown from $31.2 million the previous August | Texas Tribune, 20 Feb 2026 (KSAT link above) |
| Roughly 35% drop in total international enrollment | Texas Tribune, 20 Feb 2026. My own figure from the fact sheets is 35.3%. |
| "more than two resident students" to make up for one full-pay out-of-state student | UNT President, quoted in the same article |
| Deficit reduced to about $5 million during fiscal year 2025-26 | Community Impact, Nov 2026: https://communityimpact.com/denton/education/unt-cuts-45m-deficit-by-89-despite-loss-of-4k-foreign-students/ |

Texas waiver list: https://www.highered.texas.gov/exemptions-and-waivers-information-for-institutions

## Known gaps

- UNT's fact sheets give non-resident students for all levels together. The undergraduate and graduate split is not printed,
  so the back-test applies graduate rates to all 2,703 lost students. Graduate headcount fell by 2,592 over the same year,
  which suggests most of them were graduate students.
- UNT's fall 2024 fact sheet prints 7,664 non-resident students in its ethnicity table and 7,140 in its residency table.
  I use the ethnicity table for all three years so the series is consistent.
- IPEDS and the UNT fact sheet differ slightly for fall 2023 (total enrollment 47,507 vs 46,724, graduate 13,649 vs 13,211).
  The definitions are not identical. A test keeps them within 5%.
