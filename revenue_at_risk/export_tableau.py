"""
One long file for Tableau: tableau/dashboard_data.csv

Each sheet in the workbook filters on the `chart` column, so the dashboard needs
a single data source and no joins.

    python revenue_at_risk/export_tableau.py
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "outputs"

SHORT = {
    "The University of Texas at Dallas": "UT Dallas",
    "University of North Texas": "UNT",
    "The University of Texas at Arlington": "UT Arlington",
    "Texas A & M University-College Station": "Texas A&M",
    "The University of Texas at Austin": "UT Austin",
    "University of Houston": "Houston",
    "Texas Tech University": "Texas Tech",
    "The University of Texas at San Antonio": "UTSA",
}


def main():
    exposure = pd.read_csv(OUT / "exposure_by_university.csv")
    results = pd.read_csv(OUT / "scenario_results.csv")
    trend = pd.read_csv(OUT / "nonresident_grad_trend.csv")
    bridge = pd.read_csv(OUT / "unt_bridge.csv", index_col="measure")["value"]

    frames = []

    # 1. exposure by university, low and high
    e = exposure.melt(id_vars=["institution", "grad_nonres", "nonres_share_of_grad", "exposure_high_pct_net_tuition"],
                      value_vars=["exposure_low", "exposure_high"], var_name="case", value_name="value")
    e["case"] = e["case"].map({"exposure_low": "Low (in-state rate)", "exposure_high": "High (out-of-state rate)"})
    e["chart"] = "exposure"
    frames.append(e)

    # 2. scenarios by university
    s = results.melt(id_vars=["institution", "scenario", "decline", "students_lost"],
                     value_vars=["at_risk_low", "at_risk_high"], var_name="case", value_name="value")
    s["case"] = s["case"].map({"at_risk_low": "Low (in-state rate)", "at_risk_high": "High (out-of-state rate)"})
    s["chart"] = "scenario"
    frames.append(s)

    # 3. headcount trend
    t = trend.rename(columns={"grad_nonres": "value"})[["institution", "year", "value", "grad_total", "nonres_share_of_grad"]]
    t["chart"] = "trend"
    frames.append(t)

    # 4. UNT back-test
    b = pd.DataFrame({
        "institution": "University of North Texas",
        "case": ["Low (in-state rate)", "High (out-of-state rate)"],
        "value": [bridge["tuition_lost_low"], bridge["tuition_lost_high"]],
        "students_lost": bridge["nonresident_students_lost"],
        "chart": "unt_backtest",
    })
    frames.append(b)

    out = pd.concat(frames, ignore_index=True)
    out["short_name"] = out["institution"].map(SHORT).fillna(out["institution"])
    cols = ["chart", "institution", "short_name", "year", "scenario", "decline", "case", "value", "students_lost",
            "grad_nonres", "grad_total", "nonres_share_of_grad", "exposure_high_pct_net_tuition"]
    (HERE / "tableau").mkdir(exist_ok=True)
    out[cols].to_csv(HERE / "tableau" / "dashboard_data.csv", index=False)
    print(f"wrote tableau/dashboard_data.csv: {len(out)} rows")


if __name__ == "__main__":
    main()
