"""
Tuition revenue at risk from a drop in international graduate students,
Texas public universities.

Everything here comes from four small files in data/ (see data/README.md for
where each one was pulled from). Run it from the repo root:

    python revenue_at_risk/model.py

It writes the result tables to revenue_at_risk/outputs/ and prints the
headline numbers. The Excel workbook and the Tableau file are built from the
same tables, and tests/test_revenue_model.py checks they agree.
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
OUT = HERE / "outputs"

BASE_YEAR = 2023                 # latest fall enrollment file IPEDS has released
PT_CREDIT_HOURS_PER_YEAR = 12    # assumption: a part-time grad student takes 6 hours in fall and 6 in spring
UNT = 227216

# Carnegie 2021 codes 25-27 are medical schools and health science centers.
# Their tuition works differently (professional programs), so they are left out.
HEALTH_CODES = [25, 26, 27]


def load_base_year():
    """One row per university for fall 2023, with tuition and finance joined on."""
    enroll = pd.read_csv(DATA / "ipeds_fall_enrollment_2018_2023.csv")
    inst = pd.read_csv(DATA / "ipeds_institutions_tuition_2023_24.csv")
    fin = pd.read_csv(DATA / "ipeds_finance_fy2023.csv")

    inst = inst[~inst["carnegie_2021"].isin(HEALTH_CODES)]
    base = enroll[enroll["year"] == BASE_YEAR].merge(inst, on="unitid").merge(fin, on="unitid")
    return base.sort_values("institution").reset_index(drop=True)


def add_exposure(df, pt_hours=PT_CREDIT_HOURS_PER_YEAR):
    """
    Tuition and fees billed to nonresident (international) graduate students in a year.

    High case: every one of them pays the published out-of-state rate.
    Low case:  every one of them pays the in-state rate. Texas lets nonresident
               teaching and research assistants and competitive scholarship
               holders pay resident tuition, so the truth sits between the two.
    """
    df = df.copy()
    df["rate_outstate"] = df["grad_outstate_tuition"] + df["grad_outstate_fees"]
    df["rate_instate"] = df["grad_instate_tuition"] + df["grad_instate_fees"]

    df["exposure_high"] = (df["ft_grad_nonres"] * df["rate_outstate"]
                           + df["pt_grad_nonres"] * df["grad_outstate_per_credit_hour"] * pt_hours)
    df["exposure_low"] = (df["ft_grad_nonres"] * df["rate_instate"]
                          + df["pt_grad_nonres"] * df["grad_instate_per_credit_hour"] * pt_hours)

    df["nonres_share_of_grad"] = df["grad_nonres"] / df["grad_total"]
    df["exposure_high_pct_net_tuition"] = df["exposure_high"] / df["net_tuition_and_fees"]
    df["exposure_low_pct_net_tuition"] = df["exposure_low"] / df["net_tuition_and_fees"]
    # how many full-time resident grad students bring in the same tuition and fees as one nonresident
    df["replacement_ratio"] = df["rate_outstate"] / df["rate_instate"]
    return df


def run_scenarios(exposure, scenarios):
    """Apply each decline to every school. Long table: one row per school per scenario."""
    rows = []
    for _, s in scenarios.iterrows():
        pct = s["decline_in_nonresident_graduate_students"]
        t = exposure[["unitid", "institution", "grad_nonres", "exposure_high", "exposure_low",
                      "rate_instate", "net_tuition_and_fees"]].copy()
        t["scenario"] = s["scenario"]
        t["decline"] = pct
        t["students_lost"] = t["grad_nonres"] * pct
        t["at_risk_high"] = t["exposure_high"] * pct
        t["at_risk_low"] = t["exposure_low"] * pct
        t["at_risk_high_pct_net_tuition"] = t["at_risk_high"] / t["net_tuition_and_fees"]
        # full-time resident grad students needed to bring back the high-case dollars
        t["residents_to_replace_high"] = t["at_risk_high"] / t["rate_instate"]
        rows.append(t)
    cols = ["scenario", "decline", "unitid", "institution", "students_lost", "at_risk_high",
            "at_risk_low", "at_risk_high_pct_net_tuition", "residents_to_replace_high"]
    return pd.concat(rows, ignore_index=True)[cols]


def unt_bridge():
    """
    Back-test on UNT, the one school where the drop has already been published.
    Uses UNT's own fact sheets (fall 2024 and fall 2025), not IPEDS, because IPEDS
    has not released those years yet.
    """
    fs = pd.read_csv(DATA / "unt_fact_sheets.csv").set_index("fall")
    f24, f25 = fs.loc[2024], fs.loc[2025]

    lost_nonres = f24["nonresident_alien_all_levels"] - f25["nonresident_alien_all_levels"]
    lost_grad = f24["graduate_total"] - f25["graduate_total"]
    rate_nonres = f25["grad_nonresident_per_semester_9hrs"] * 2
    rate_res = f25["grad_resident_per_semester_9hrs"] * 2

    return pd.Series({
        "nonresident_students_fall_2024": f24["nonresident_alien_all_levels"],
        "nonresident_students_fall_2025": f25["nonresident_alien_all_levels"],
        "nonresident_students_lost": lost_nonres,
        "nonresident_decline_pct": lost_nonres / f24["nonresident_alien_all_levels"],
        "graduate_students_lost": lost_grad,
        "graduate_decline_pct": lost_grad / f24["graduate_total"],
        "annual_rate_nonresident": rate_nonres,
        "annual_rate_resident": rate_res,
        "tuition_lost_high": lost_nonres * rate_nonres,
        "tuition_lost_low": lost_nonres * rate_res,
        "replacement_ratio": rate_nonres / rate_res,
        "residents_to_replace_high": lost_nonres * rate_nonres / rate_res,
    })


def trend():
    """Nonresident graduate headcount by school and year, 2018 to 2023."""
    enroll = pd.read_csv(DATA / "ipeds_fall_enrollment_2018_2023.csv")
    inst = pd.read_csv(DATA / "ipeds_institutions_tuition_2023_24.csv")
    inst = inst[~inst["carnegie_2021"].isin(HEALTH_CODES)][["unitid", "institution"]]
    t = enroll.merge(inst, on="unitid")
    t["nonres_share_of_grad"] = t["grad_nonres"] / t["grad_total"]
    return t[["year", "unitid", "institution", "grad_total", "grad_nonres", "nonres_share_of_grad"]]


def main():
    OUT.mkdir(exist_ok=True)
    scenarios = pd.read_csv(DATA / "scenarios.csv")

    exposure = add_exposure(load_base_year())
    by_scenario = run_scenarios(exposure, scenarios)
    bridge = unt_bridge()
    history = trend()

    exposure.to_csv(OUT / "exposure_by_university.csv", index=False)
    by_scenario.to_csv(OUT / "scenario_results.csv", index=False)
    bridge.rename("value").to_csv(OUT / "unt_bridge.csv", index_label="measure")
    history.to_csv(OUT / "nonresident_grad_trend.csv", index=False)

    print(f"{len(exposure)} universities, fall {BASE_YEAR}")
    print(f"nonresident graduate students: {exposure['grad_nonres'].sum():,}")
    print(f"exposure: ${exposure['exposure_low'].sum() / 1e6:,.1f}M (all at in-state rate) "
          f"to ${exposure['exposure_high'].sum() / 1e6:,.1f}M (all at out-of-state rate)")

    top = exposure.sort_values("exposure_high", ascending=False).head(5)
    print("\ntop 5 by high-case exposure:")
    for _, r in top.iterrows():
        print(f"  {r['institution']:<45} {r['grad_nonres']:>6,}  ${r['exposure_high'] / 1e6:>6.1f}M  "
              f"{r['exposure_high_pct_net_tuition']:.0%} of net tuition")

    print("\nstatewide dollars at risk by scenario (low to high):")
    totals = by_scenario.groupby(["scenario", "decline"], sort=False)[["at_risk_low", "at_risk_high"]].sum()
    for (name, pct), r in totals.iterrows():
        print(f"  {name:<18} -{pct:.0%}   ${r['at_risk_low'] / 1e6:>6.1f}M to ${r['at_risk_high'] / 1e6:>6.1f}M")

    print("\nUNT back-test, fall 2024 to fall 2025 (fact sheets):")
    print(f"  nonresident students lost: {bridge['nonresident_students_lost']:,.0f} "
          f"({bridge['nonresident_decline_pct']:.1%})")
    print(f"  tuition and fees on those students: ${bridge['tuition_lost_low'] / 1e6:.1f}M to "
          f"${bridge['tuition_lost_high'] / 1e6:.1f}M a year")
    print(f"  residents needed per lost nonresident: {bridge['replacement_ratio']:.2f}")


if __name__ == "__main__":
    main()
