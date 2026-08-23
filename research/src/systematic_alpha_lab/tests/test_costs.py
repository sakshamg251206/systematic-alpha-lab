import numpy as np
import pandas as pd
import pytest

from systematic_alpha_lab.backtest.costs import (
    calculate_transaction_costs,
    calculate_net_returns,
    TransactionCostModel
)


def test_transaction_cost_calculation():
    """Verify cost = turnover * bps / 10000."""
    dates = pd.date_range("2020-01-01", periods=4)
    turnover = pd.Series([0.0, 0.5, 1.0, 0.2], index=dates)

    # 10 bps test (0.0010)
    costs_10bps = calculate_transaction_costs(turnover, bps=10.0)
    assert costs_10bps.iloc[0] == 0.0
    assert pytest.approx(costs_10bps.iloc[1], abs=1e-7) == 0.5 * 0.0010 # 0.0005
    assert pytest.approx(costs_10bps.iloc[2], abs=1e-7) == 1.0 * 0.0010 # 0.0010
    assert pytest.approx(costs_10bps.iloc[3], abs=1e-7) == 0.2 * 0.0010 # 0.0002


def test_bps_sensitivity_levels():
    """Test cost calculation across 1, 5, 10, 25 bps."""
    turnover = pd.Series([1.0])
    gross_ret = pd.Series([0.01]) # +1.0%

    cost_model = TransactionCostModel(default_bps=10.0)
    sensitivity = cost_model.evaluate_cost_sensitivity(gross_ret, turnover, bps_list=[1.0, 5.0, 10.0, 25.0])

    # 1 bps cost = 0.0001 -> net ret = 0.01 - 0.0001 = 0.0099
    assert pytest.approx(sensitivity[1.0].iloc[0], abs=1e-7) == 0.0099
    
    # 5 bps cost = 0.0005 -> net ret = 0.01 - 0.0005 = 0.0095
    assert pytest.approx(sensitivity[5.0].iloc[0], abs=1e-7) == 0.0095

    # 10 bps cost = 0.0010 -> net ret = 0.01 - 0.0010 = 0.0090
    assert pytest.approx(sensitivity[10.0].iloc[0], abs=1e-7) == 0.0090

    # 25 bps cost = 0.0025 -> net ret = 0.01 - 0.0025 = 0.0075
    assert pytest.approx(sensitivity[25.0].iloc[0], abs=1e-7) == 0.0075


def test_gross_vs_net_returns():
    """Verify net return = gross return - costs."""
    dates = pd.date_range("2020-01-01", periods=3)
    gross_rets = pd.Series([0.02, -0.01, 0.015], index=dates)
    turnover = pd.Series([0.8, 0.0, 0.4], index=dates)

    net_rets, costs = calculate_net_returns(gross_rets, turnover, bps=10.0)

    # Day 0: cost = 0.8 * 0.001 = 0.0008, net = 0.02 - 0.0008 = 0.0192
    assert pytest.approx(net_rets.iloc[0], abs=1e-7) == 0.0192

    # Day 1: turnover = 0 -> cost = 0 -> net = gross = -0.01
    assert net_rets.iloc[1] == gross_rets.iloc[1]
    assert costs.iloc[1] == 0.0
