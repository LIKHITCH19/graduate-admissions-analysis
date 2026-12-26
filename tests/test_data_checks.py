"""Data checks. These run before any modelling so a bad file fails loudly."""
import sys
from pathlib import Path

import pandas as pd
import pandera.pandas as pa

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))
from src.utils import load_data  # noqa: E402

RAR = ROOT / "revenue_at_risk" / "data"

applicants = pa.DataFrameSchema({
    "serial_no": pa.Column(int, unique=True),
    "gre": pa.Column(int, pa.Check.in_range(260, 340)),
    "toefl": pa.Column(int, pa.Check.in_range(0, 120)),
    "univ_rating": pa.Column(int, pa.Check.isin([1, 2, 3, 4, 5])),
    "sop": pa.Column(float, pa.Check.in_range(1, 5)),
    "lor": pa.Column(float, pa.Check.in_range(1, 5)),
    "cgpa": pa.Column(float, pa.Check.in_range(0, 10)),
    "research": pa.Column(int, pa.Check.isin([0, 1])),
    "chance_of_admit": pa.Column(float, pa.Check.in_range(0, 1)),
}, strict=True)


def test_applicant_file_400():
    df = load_data()
    applicants.validate(df)
    assert len(df) == 400
    assert df.isna().sum().sum() == 0


def test_applicant_file_500_extends_the_400():
    big = load_data(ROOT / "data" / "Admission_Predict_Ver1.1.csv")
    applicants.validate(big)
    assert len(big) == 500
    assert (big.iloc[:400].to_numpy() == load_data().to_numpy()).all()


def test_enrollment_extract():
    ef = pd.read_csv(RAR / "ipeds_fall_enrollment_2018_2023.csv")
    assert not ef.duplicated(["year", "unitid"]).any()
    assert sorted(ef["year"].unique()) == [2018, 2019, 2020, 2021, 2022, 2023]
    # full-time plus part-time has to give the graduate total, for everyone and for nonresidents
    assert (ef["ft_grad_total"] + ef["pt_grad_total"] == ef["grad_total"]).all()
    assert (ef["ft_grad_nonres"] + ef["pt_grad_nonres"] == ef["grad_nonres"]).all()
    assert (ef["grad_nonres"] <= ef["grad_total"]).all()
    assert (ef["grad_total"] <= ef["all_total"]).all()
    assert (ef.drop(columns=["year", "unitid"]) >= 0).all().all()


def test_institution_and_finance_extracts_line_up():
    ef = pd.read_csv(RAR / "ipeds_fall_enrollment_2018_2023.csv")
    inst = pd.read_csv(RAR / "ipeds_institutions_tuition_2023_24.csv")
    fin = pd.read_csv(RAR / "ipeds_finance_fy2023.csv")
    assert inst["unitid"].is_unique and fin["unitid"].is_unique
    assert set(ef["unitid"]) == set(inst["unitid"]) == set(fin["unitid"])
    assert inst.isna().sum().sum() == 0
    # out-of-state graduate tuition is never below in-state
    assert (inst["grad_outstate_tuition"] >= inst["grad_instate_tuition"]).all()
    assert (fin[["net_tuition_and_fees", "total_revenues"]] > 0).all().all()
    assert (fin["net_tuition_and_fees"] < fin["total_revenues"]).all()


def test_unt_ipeds_agrees_with_unt_fact_sheet():
    # two independent sources for fall 2023. Definitions differ a little, so allow 5%.
    ef = pd.read_csv(RAR / "ipeds_fall_enrollment_2018_2023.csv")
    fs = pd.read_csv(RAR / "unt_fact_sheets.csv").set_index("fall")
    unt = ef[(ef["unitid"] == 227216) & (ef["year"] == 2023)].iloc[0]
    assert abs(unt["all_total"] / fs.loc[2023, "total_enrollment"] - 1) < 0.05
    assert abs(unt["all_nonres"] / fs.loc[2023, "nonresident_alien_all_levels"] - 1) < 0.05
    assert abs(unt["grad_total"] / fs.loc[2023, "graduate_total"] - 1) < 0.05
