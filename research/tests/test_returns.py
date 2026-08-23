import numpy as np
import pandas as pd
import pytest
from research.data.fetcher import compute_returns


def test_simple_returns_calculation():
    """Verify daily simple return calculation matches explicit formula."""
    dates = pd.date_range("2020-01-01", periods=4, freq="D")
    prices = pd.DataFrame({
        "SPY": [100.0, 105.0, 102.9, 108.045]
    }, index=dates)

    returns = compute_returns(prices, method="simple")

    expected_0 = np.nan
    expected_1 = (105.0 - 100.0) / 100.0  # +0.05
    expected_2 = (102.9 - 105.0) / 105.0  # -0.02
    expected_3 = (108.045 - 102.9) / 102.9 # +0.05

    assert np.isnan(returns.loc[dates[0], "SPY"])
    assert pytest.approx(returns.loc[dates[1], "SPY"], rel=1e-6) == expected_1
    assert pytest.approx(returns.loc[dates[2], "SPY"], rel=1e-6) == expected_2
    assert pytest.approx(returns.loc[dates[3], "SPY"], rel=1e-6) == expected_3


def test_log_returns_calculation():
    """Verify log return calculation matches np.log(P_t / P_{t-1})."""
    dates = pd.date_range("2020-01-01", periods=4, freq="D")
    prices = pd.DataFrame({
        "QQQ": [200.0, 210.0, 199.5, 205.485]
    }, index=dates)

    log_returns = compute_returns(prices, method="log")
    simple_returns = compute_returns(prices, method="simple")

    # Relationship check: simple_return == exp(log_return) - 1
    converted_simple = np.exp(log_returns.dropna()) - 1.0
    pd.testing.assert_series_equal(
        converted_simple["QQQ"],
        simple_returns["QQQ"].dropna(),
        check_names=False
    )


def test_pre_inception_nan_returns():
    """Verify returns are NaN prior to inception and on inception date."""
    dates = pd.date_range("2006-01-03", periods=5, freq="D")
    prices = pd.DataFrame({
        "ESTABLISHED": [10.0, 10.2, 10.1, 10.5, 10.4],
        "LATE_ENTRY":  [np.nan, np.nan, 50.0, 52.5, 51.0] # Inception at t=2
    }, index=dates)

    returns = compute_returns(prices, method="simple")

    # LATE_ENTRY pre-inception (t=0, t=1) and inception day (t=2) must be NaN
    assert np.isnan(returns.loc[dates[0], "LATE_ENTRY"])
    assert np.isnan(returns.loc[dates[1], "LATE_ENTRY"])
    assert np.isnan(returns.loc[dates[2], "LATE_ENTRY"])

    # t=3 has valid return: (52.5 - 50.0) / 50.0 = 0.05
    assert pytest.approx(returns.loc[dates[3], "LATE_ENTRY"], rel=1e-6) == 0.05


def test_invalid_return_method():
    """Verify ValueError raised when unknown return calculation method is passed."""
    prices = pd.DataFrame({"SPY": [100.0, 101.0]}, index=pd.date_range("2020-01-01", periods=2))
    with pytest.raises(ValueError, match="Unsupported return computation method"):
        compute_returns(prices, method="unknown_method")


def test_no_lookahead_shift_in_returns():
    """Verify return at date t relies only on prices at t and t-1, never t+1."""
    dates = pd.date_range("2020-01-01", periods=3, freq="D")
    prices_v1 = pd.DataFrame({"SPY": [100.0, 110.0, 120.0]}, index=dates)
    prices_v2 = pd.DataFrame({"SPY": [100.0, 110.0, 999.0]}, index=dates) # Only t=2 modified

    returns_v1 = compute_returns(prices_v1, method="simple")
    returns_v2 = compute_returns(prices_v2, method="simple")

    # Return at t=1 (2020-01-02) MUST be identical regardless of price at t=2 (2020-01-03)
    assert returns_v1.loc[dates[1], "SPY"] == returns_v2.loc[dates[1], "SPY"]
