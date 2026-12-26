"""Checks on the revenue-at-risk model, and that the Excel workbook agrees with it."""
import sys
from pathlib import Path

import pandas as pd
import pytest
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "revenue_at_risk"))
import model  # noqa: E402

XLSX = ROOT / "revenue_at_risk" / "excel" / "tuition_revenue_at_risk.xlsx"


@pytest.fixture(scope="module")
def exposure():
    return model.add_exposure(model.load_base_year())


@pytest.fixture(scope="module")
def scenarios():
    return pd.read_csv(model.DATA / "scenarios.csv")


def test_scope(exposure):
    assert len(exposure) == 35
    assert not exposure["carnegie_2021"].isin(model.HEALTH_CODES).any()
    assert exposure["grad_nonres"].sum() == 38024


def test_unt_by_hand(exposure):
    # worked by hand from the IPEDS rows:
    # 6,885 full-time x (14,720 + 1,902) + 635 part-time x 923 x 12 hours
    unt = exposure[exposure["unitid"] == model.UNT].iloc[0]
    assert unt["exposure_high"] == 6885 * 16622 + 635 * 923 * 12 == 121475730
    assert unt["exposure_low"] == 6885 * 9062 + 635 * 503 * 12 == 66224730
    assert unt["replacement_ratio"] == pytest.approx(16622 / 9062)


def test_low_is_never_above_high(exposure):
    assert (exposure["exposure_low"] <= exposure["exposure_high"]).all()


def test_scenarios_scale_with_the_decline(exposure, scenarios):
    res = model.run_scenarios(exposure, scenarios)
    for _, s in scenarios.iterrows():
        part = res[res["scenario"] == s["scenario"]]
        pct = s["decline_in_nonresident_graduate_students"]
        assert part["at_risk_high"].sum() == pytest.approx(exposure["exposure_high"].sum() * pct)
        assert part["students_lost"].sum() == pytest.approx(exposure["grad_nonres"].sum() * pct)
    assert len(res) == len(exposure) * len(scenarios)


def test_no_decline_means_no_loss(exposure):
    zero = pd.DataFrame({"scenario": ["none"], "decline_in_nonresident_graduate_students": [0.0]})
    res = model.run_scenarios(exposure, zero)
    assert res["at_risk_high"].sum() == 0


def test_unt_bridge():
    b = model.unt_bridge()
    assert b["nonresident_students_lost"] == 7664 - 4961
    assert b["tuition_lost_high"] == pytest.approx(2703 * 8190.58 * 2)
    assert b["tuition_lost_low"] == pytest.approx(2703 * 4545.58 * 2)
    assert 1.7 < b["replacement_ratio"] < 1.9


def test_outputs_on_disk_are_current(exposure, scenarios):
    # the committed csvs are what the charts, workbook and Tableau file are built from
    saved = pd.read_csv(model.OUT / "exposure_by_university.csv")
    assert saved["exposure_high"].sum() == exposure["exposure_high"].sum()
    saved_s = pd.read_csv(model.OUT / "scenario_results.csv")
    assert saved_s["at_risk_high"].sum() == pytest.approx(model.run_scenarios(exposure, scenarios)["at_risk_high"].sum())


def test_workbook_matches_python(exposure):
    wb = load_workbook(XLSX, data_only=True)
    checks = wb["Checks"]
    statuses = [row[4] for row in checks.iter_rows(min_row=4, values_only=True) if row[0] and row[4]]
    assert statuses and all(s == "OK" for s in statuses), "workbook has no stored values or a check failed"

    summary = wb["Summary"]
    assert summary["B4"].value == exposure["grad_nonres"].sum()
    assert summary["B6"].value == pytest.approx(exposure["exposure_high"].sum())
    assert summary["B5"].value == pytest.approx(exposure["exposure_low"].sum())


def test_workbook_formulas_have_no_typed_in_numbers():
    # Calc should only reference other cells
    import re
    ws = load_workbook(XLSX)["Calc"]
    for row in ws.iter_rows(min_row=5):
        for cell in row:
            if isinstance(cell.value, str) and cell.value.startswith("="):
                stripped = re.sub(r"\$?[A-Z]{1,2}\$?\d+", "", cell.value)
                assert not re.search(r"\d", stripped), f"{cell.coordinate}: {cell.value}"
