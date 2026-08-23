import numpy as np
import pandas as pd
import pytest

from systematic_alpha_lab.signals.momentum_ts import compute_ts_momentum
from systematic_alpha_lab.portfolio.rebalance import apply_monthly_rebalance, get_month_end_dates
from systematic_alpha_lab.backtest.engine import run_backtest


def test_no_lookahead_in_backtest_engine():
    """
    Verify modifying price at day T+1 has ZERO impact on 
    portfolio positions or returns recorded at day T.
    """
    dates = pd.date_range("2020-01-01", periods=300, freq="D")
    np.random.seed(999)
    p1 = 100.0 * np.exp(np.cumsum(np.random.normal(0.001, 0.01, 300)))
    p2 = 50.0 * np.exp(np.cumsum(np.random.normal(0.0005, 0.012, 300)))
    
    prices_orig = pd.DataFrame({"A1": p1, "A2": p2}, index=dates)
    prices_mod = prices_orig.copy()

    target_idx = 260
    target_date = dates[target_idx]
    
    # Modify future price at target_date + 1 day
    next_date = dates[target_idx + 1]
    prices_mod.loc[next_date, "A1"] = prices_mod.loc[next_date, "A1"] * 10.0

    # Generate signals & execute backtest
    _, _, w_orig = compute_ts_momentum(prices_orig, lookback=252, lag=1)
    _, _, w_mod = compute_ts_momentum(prices_mod, lookback=252, lag=1)

    bt_orig, _ = run_backtest(prices_orig, w_orig)
    bt_mod, _ = run_backtest(prices_mod, w_mod)

    # Position at target_date must be identical
    pd.testing.assert_series_equal(
        w_orig.loc[target_date],
        w_mod.loc[target_date],
        check_names=False
    )

    # NAV at target_date must be identical
    assert pytest.approx(bt_orig.loc[target_date, "nav"], abs=1e-5) == bt_mod.loc[target_date, "nav"]


def test_monthly_rebalance_lag():
    """Verify month-end signals execute on the first trading day of next month."""
    dates = pd.date_range("2020-01-01", periods=60, freq="D")
    daily_weights = pd.DataFrame({"A1": np.linspace(0.1, 0.9, 60)}, index=dates)

    exec_w, turnover = apply_monthly_rebalance(daily_weights, lag=1)

    month_ends = get_month_end_dates(dates)
    jan_end = month_ends[0] # Jan 31
    feb_start = dates[dates > jan_end][0] # Feb 1

    # Position on Jan 31 uses Dec signal
    # Position on Feb 1 uses Jan 31 signal
    jan_31_signal = daily_weights.loc[jan_end, "A1"]
    feb_1_exec = exec_w.loc[feb_start, "A1"]

    assert pytest.approx(feb_1_exec, abs=1e-6) == jan_31_signal
