"""
Rebuilds the three IPEDS extracts in data/ from the complete data files on nces.ed.gov.

    python revenue_at_risk/fetch_ipeds.py            # download and overwrite data/
    python revenue_at_risk/fetch_ipeds.py --check    # download and compare with what is in data/

Files used (https://nces.ed.gov/ipeds/datacenter/data/<name>.zip):
    HD2023      directory: name, state, control, sector, Carnegie class
    EF2018A to EF2023A   fall enrollment by level and race/ethnicity
    IC2023_AY   published tuition and fees, 2023-24
    F2223_F1A   finance, public institutions, fiscal year 2023

Where a zip holds a revised file (name ends in _rv) that one is used.
Kept to the standard library plus pandas so it runs anywhere.
"""
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

BASE = "https://nces.ed.gov/ipeds/datacenter/data/"
DATA = Path(__file__).resolve().parent / "data"
YEARS = range(2018, 2024)

# EFALEVEL codes in the fall enrollment file
ALL_STUDENTS, GRADUATE, FT_GRADUATE, PT_GRADUATE = 1, 12, 32, 52


def read_ipeds(name):
    """Download one complete data file and return it as a DataFrame."""
    req = urllib.request.Request(BASE + name + ".zip", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        z = zipfile.ZipFile(io.BytesIO(resp.read()))
    csvs = [n for n in z.namelist() if n.lower().endswith(".csv")]
    revised = [n for n in csvs if n.lower().endswith("_rv.csv")]
    df = pd.read_csv(z.open((revised or csvs)[0]), encoding="latin1", low_memory=False)
    df.columns = df.columns.str.strip().str.replace("\ufeff", "").str.replace("ï»¿", "")
    return df


def texas_public_universities():
    """Texas, public, four-year, offering a master's degree or higher."""
    hd = read_ipeds("HD2023")
    keep = hd[(hd["STABBR"] == "TX") & (hd["CONTROL"] == 1) & (hd["SECTOR"] == 1) & (hd["HLOFFER"] >= 7)]
    return keep[["UNITID", "INSTNM", "CITY", "C21BASIC", "F1SYSNAM"]]


def build_enrollment(ids):
    frames = []
    for year in YEARS:
        ef = read_ipeds(f"EF{year}A")
        ef = ef[ef["UNITID"].isin(ids)]
        wide = {}
        for code, label in [(ALL_STUDENTS, "all"), (GRADUATE, "grad"), (FT_GRADUATE, "ft_grad"), (PT_GRADUATE, "pt_grad")]:
            part = ef[ef["EFALEVEL"] == code].set_index("UNITID")
            wide[f"{label}_total"] = part["EFTOTLT"]
            wide[f"{label}_nonres"] = part["EFNRALT"]
        t = pd.DataFrame(wide).dropna(subset=["all_total"]).fillna(0).astype(int)
        t.insert(0, "year", year)
        frames.append(t.reset_index().rename(columns={"UNITID": "unitid"}))
    out = pd.concat(frames, ignore_index=True)
    return out[["year", "unitid", "all_total", "all_nonres", "grad_total", "grad_nonres",
                "ft_grad_total", "ft_grad_nonres", "pt_grad_total", "pt_grad_nonres"]].sort_values(["year", "unitid"])


def build_institutions(directory):
    ic = read_ipeds("IC2023_AY")
    cols = {"TUITION6": "grad_instate_tuition", "FEE6": "grad_instate_fees", "HRCHG6": "grad_instate_per_credit_hour",
            "TUITION7": "grad_outstate_tuition", "FEE7": "grad_outstate_fees", "HRCHG7": "grad_outstate_per_credit_hour"}
    t = directory.merge(ic[["UNITID"] + list(cols)], on="UNITID").rename(columns=cols)
    t = t.rename(columns={"UNITID": "unitid", "INSTNM": "institution", "CITY": "city",
                          "C21BASIC": "carnegie_2021", "F1SYSNAM": "system"})
    for c in ["institution", "city", "system"]:
        t[c] = t[c].astype(str).str.strip()
    t["system"] = t["system"].replace("-2", "No system")
    return t.sort_values("unitid")


def build_finance(ids):
    f = read_ipeds("F2223_F1A")
    f = f[f["UNITID"].isin(ids)][["UNITID", "F1B01", "F1B11", "F1B25"]]
    f.columns = ["unitid", "net_tuition_and_fees", "state_appropriations", "total_revenues"]
    return f.sort_values("unitid")


def main(check=False):
    directory = texas_public_universities()
    ids = set(directory["UNITID"])
    built = {
        "ipeds_fall_enrollment_2018_2023.csv": build_enrollment(ids),
        "ipeds_institutions_tuition_2023_24.csv": build_institutions(directory),
        "ipeds_finance_fy2023.csv": build_finance(ids),
    }
    problems = 0
    for name, new in built.items():
        new = new.reset_index(drop=True)
        if check:
            old = pd.read_csv(DATA / name)
            same = old.shape == new.shape and (old.astype(str).to_numpy() == new.astype(str).to_numpy()).all()
            print(f"{name}: {'matches NCES' if same else 'DIFFERENT from NCES'}")
            problems += 0 if same else 1
        else:
            new.to_csv(DATA / name, index=False)
            print(f"wrote {name}: {len(new)} rows")
    return problems


if __name__ == "__main__":
    sys.exit(main(check="--check" in sys.argv))
