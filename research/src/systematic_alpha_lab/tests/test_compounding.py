import numpy as np
import pandas as pd
import pytest

from systematic_alpha_lab.backtest.metrics import (
    calculate_cagr,
    calculate_max_drawdown,
    calculate_annualized_volatility,
    calculate_sharpe_ratio
)
from systematic_alpha_lab.backtest.engine import run_backtest


def test_nav_compounding_math():
    """Verify daily NAV compounding matches NAV_0 * prod(1 + r_t)."""
    dates = pd.date_range("2020-01-01", periods=4)
    prices = pd.DataFrame({
        "SPY": [100.0, 102.0, 105.06, 102.9588] # Returns: +2%, +3%, -2%
    }, index=dates)

    weights = pd.DataFrame({
        "SPY": [1.0, 1.0, 1.0, 1.0]
    }, index=dates)

    # Zero cost for clean math test
    bt_df, _ = run_backtest(prices, weights, initial_capital=100000.0, cost_bps=0.0)

    # Return on day 1 (t=1): (102.0 - 100.0)/100.0 = +0.02
    # NAV at t=1: 100000 * 1.02 = 102000.0
    # Day 2: (105.06 - 102.0)/102.0 = +0.03 -> NAV = 102000 * 1.03 = 105060.0
    # Day 3: (102.9588 - 105.06)/105.06 = -0.02 -> NAV = 105060 * 0.98 = 102958.8
    nav = bt_df["nav"]
    assert pytest.approx(nav.iloc[1], abs=1e-2) == 102000.0
    assert pytest.approx(nav.iloc[2], abs=1e-2) == 105060.0
    assert pytest.approx(nav.iloc[3], abs=1e-2) == 102958.8


def test_cagr_calculation():
    """Verify CAGR calculation over exactly 252 trading days."""
    dates = pd.date_range("2020-01-01", periods=252, freq="D")
    
    # 10% total growth over 1 year (252 days) -> CAGR = 10.0%
    nav_1y = pd.Series(np.linspace(100.0, 110.0, 252), index=dates)
    cagr_1y = calculate_cagr(nav_1y)
    assert pytest.approx(cagr_1y, abs=1e-4) == 0.10


def test_max_drawdown_calculation():
    """Verify Max Drawdown calculation."""
    dates = pd.date_range("2020-01-01", periods=5)
    # Peak at 150 (t=2), drops to 120 (t=3) -> drawdown = (120 - 150)/150 = -0.20 (-20%)
    nav_series = pd.Series([100.0, 120.0, 150.0, 120.0, 135.0], index=dates)
    
    max_dd = calculate_max_drawdown(nav_series)
    assert pytest.approx(max_dd, abs=1e-6) == -0.20
