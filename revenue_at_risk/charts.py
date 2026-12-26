"""
Charts for the README. Run after model.py:

    python revenue_at_risk/charts.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "outputs"
IMG = HERE.parent / "images"

BLUE = "#2a78d6"
ORANGE = "#eb6834"
GREY = "#8a8985"
LIGHT = "#c9d9ee"

SHORT = {
    "The University of Texas at Dallas": "UT Dallas",
    "University of North Texas": "UNT",
    "The University of Texas at Arlington": "UT Arlington",
    "Texas A & M University-College Station": "Texas A&M",
    "The University of Texas at Austin": "UT Austin",
    "University of Houston": "Houston",
    "Texas Tech University": "Texas Tech",
    "Lamar University": "Lamar",
    "The University of Texas at San Antonio": "UTSA",
    "Texas State University": "Texas State",
}

# Texas A&M and UT Arlington finish 222 students apart, so their labels need a small push
NUDGE = {"Texas A & M University-College Station": 130, "The University of Texas at Arlington": -130}

plt.rcParams.update({
    "figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.25, "axes.titleweight": "bold",
    "axes.titlesize": 12, "font.size": 10,
})


def trend_chart():
    t = pd.read_csv(OUT / "nonresident_grad_trend.csv")
    latest = t[t["year"] == t["year"].max()].sort_values("grad_nonres", ascending=False)
    top = latest["institution"].head(5).tolist()

    fig, ax = plt.subplots(figsize=(8, 4.5))
    for name in reversed(top):
        s = t[t["institution"] == name].sort_values("year")
        is_unt = name == "University of North Texas"
        ax.plot(s["year"], s["grad_nonres"], color=BLUE if is_unt else GREY,
                lw=2.5 if is_unt else 1.5, marker="o", ms=4)
        y_label = s["grad_nonres"].iloc[-1] + NUDGE.get(name, 0)
        ax.text(s["year"].iloc[-1] + 0.08, y_label, SHORT.get(name, name),
                va="center", fontsize=9, color=BLUE if is_unt else "#444444",
                fontweight="bold" if is_unt else "normal")
    ax.set_xlim(2017.8, 2024.1)
    ax.set_xticks(range(2018, 2024))
    ax.set_ylim(0, None)
    ax.set_ylabel("nonresident graduate students (fall)")
    ax.set_title("UNT went from 1,195 to 7,520 international graduate students in five years")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
    fig.text(0.01, 0.01, "Source: IPEDS Fall Enrollment, 2018 to 2023. Five largest Texas public universities by 2023 count.",
             fontsize=8, color="#555555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(IMG / "rar_nonresident_grad_trend.png", dpi=130)
    plt.close(fig)


def exposure_chart():
    e = pd.read_csv(OUT / "exposure_by_university.csv").sort_values("exposure_high", ascending=False).head(10)
    e = e.iloc[::-1]
    names = [SHORT.get(n, n) for n in e["institution"]]

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.barh(names, e["exposure_high"] / 1e6, color=LIGHT, height=0.6, label="if all pay the out-of-state rate")
    ax.barh(names, e["exposure_low"] / 1e6, color=BLUE, height=0.6, label="if all pay the in-state rate")
    for i, (lo, hi) in enumerate(zip(e["exposure_low"] / 1e6, e["exposure_high"] / 1e6)):
        ax.text(hi + 2, i, f"\\${lo:,.0f}M to \\${hi:,.0f}M", va="center", fontsize=9)
    ax.set_xlim(0, 215)
    ax.set_xlabel("tuition and fees billed to nonresident graduate students in a year, \\$ millions")
    ax.set_title("Where the tuition exposure sits, fall 2023")
    ax.grid(axis="y", visible=False)
    ax.legend(frameon=False, loc="lower right", fontsize=9)
    fig.text(0.01, 0.01, "Source: IPEDS Fall Enrollment 2023 and published 2023-24 graduate tuition and fees. My calculation.",
             fontsize=8, color="#555555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(IMG / "rar_exposure_top10.png", dpi=130)
    plt.close(fig)


def scenario_chart():
    r = pd.read_csv(OUT / "scenario_results.csv")
    tot = r.groupby(["scenario", "decline"], sort=False)[["at_risk_low", "at_risk_high"]].sum().reset_index()
    labels = [f"{s}\n(-{d:.0%})" for s, d in zip(tot["scenario"], tot["decline"])]

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(labels, tot["at_risk_high"] / 1e6, color=LIGHT, width=0.55, label="high (out-of-state rate)")
    ax.bar(labels, tot["at_risk_low"] / 1e6, color=BLUE, width=0.55, label="low (in-state rate)")
    for i, (lo, hi) in enumerate(zip(tot["at_risk_low"] / 1e6, tot["at_risk_high"] / 1e6)):
        ax.text(i, hi + 6, f"\\${lo:,.0f}M to \\${hi:,.0f}M", ha="center", fontsize=9)
    ax.set_ylim(0, 400)
    ax.set_ylabel("tuition and fees at risk per year, \\$ millions")
    ax.set_title("Statewide dollars at risk under three declines")
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    fig.tight_layout()
    fig.savefig(IMG / "rar_scenarios.png", dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    trend_chart()
    exposure_chart()
    scenario_chart()
    print("charts written to images/")
