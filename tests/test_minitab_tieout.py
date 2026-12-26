"""
Tie-out: the Python numbers have to match the Minitab output from the original report.

The expected values below are typed from the files in minitab_output/. If a notebook
change ever moves one of these, this fails before it reaches the README.
"""
import sys
from pathlib import Path

import numpy as np
import pytest
import statsmodels.formula.api as smf
from scipy import stats

sys.path.append(str(Path(__file__).resolve().parents[1]))
from src.utils import load_data  # noqa: E402


@pytest.fixture(scope="module")
def df():
    return load_data()


@pytest.fixture(scope="module")
def model(df):
    return smf.ols("chance_of_admit ~ gre + cgpa", data=df).fit()


def test_module1_normal_probability():
    # Minitab: P(X <= 9) = 0.749440 for Normal(8.63, 0.55)
    assert stats.norm.cdf(9, 8.63, 0.55) == pytest.approx(0.749440, abs=1e-6)


def test_module2_z_interval():
    # Minitab: N 50, mean 316.56, sigma 11.28 -> (313.43, 319.69)
    half = stats.norm.ppf(0.975) * 11.28 / np.sqrt(50)
    assert round(316.56 - half, 2) == 313.43
    assert round(316.56 + half, 2) == 319.69


def test_module3_t_test():
    # Minitab: T = -0.97, P = 0.168, 95% upper bound 0.7646
    se = 0.13 / np.sqrt(40)
    t = (0.73 - 0.75) / se
    assert round(t, 2) == -0.97
    assert round(stats.t.cdf(t, 39), 3) == 0.168
    assert round(0.73 - stats.t.ppf(0.05, 39) * se, 4) == 0.7646


def test_module4_coefficients(model):
    # Minitab: Chance of Admit = -1.618 + 0.003051 GRE Score + 0.1599 CGPA
    assert round(model.params["Intercept"], 3) == -1.618
    assert round(model.params["gre"], 6) == 0.003051
    assert round(model.params["cgpa"], 4) == 0.1599


def test_module4_t_values(model):
    assert round(model.tvalues["Intercept"], 2) == -15.24
    assert round(model.tvalues["gre"], 2) == 5.78
    assert round(model.tvalues["cgpa"], 2) == 15.76


def test_module4_model_summary(model):
    # Minitab: S 0.0668949, R-sq 78.11%, R-sq(adj) 78.00%, F 708.18
    assert np.sqrt(model.mse_resid) == pytest.approx(0.0668949, abs=5e-8)
    assert round(model.rsquared * 100, 2) == 78.11
    assert round(model.rsquared_adj * 100, 2) == 78.00
    assert round(model.fvalue, 2) == 708.18


def test_module4_anova(model):
    # Minitab: Regression SS 6.33808, Error SS 1.77655 on 397 df, Total 8.11463
    assert round(model.ess, 5) == 6.33808
    assert round(model.ssr, 5) == 1.77655
    assert int(model.df_resid) == 397
    assert round(model.centered_tss, 5) == 8.11463


def test_module4_unusual_observation(model):
    # Minitab row 10: fit 0.74341, residual -0.29341, standardized residual -4.40
    assert round(model.fittedvalues.iloc[9], 5) == 0.74341
    assert round(model.resid.iloc[9], 5) == -0.29341
    assert round(model.get_influence().resid_studentized_internal[9], 2) == -4.40
