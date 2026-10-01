import numpy as np
import pandas as pd
import pytest

from systematic_alpha_lab.backtest.metrics import (
    TRADING_DAYS,
    cagr,
    calendar_year_returns,
    compute_metrics,
    drawdown_series,
    max_drawdown,
    sharpe_ratio,
    sortino_ratio,
)


def _series(values, start="2020-01-01", freq="D"):
    return pd.Series(values, index=pd.date_range(start, periods=len(values), freq=freq), dtype=float)


def test_cagr_of_a_doubling_over_two_years():
    r = pd.Series(0.0, index=pd.DatetimeIndex(["2020-01-01", "2022-01-01"]))
    r.iloc[-1] = 1.0
    assert cagr(r) == pytest.approx(2 ** (1 / (731 / 365.25)) - 1)


def test_cagr_of_total_loss_is_minus_one():
    assert cagr(_series([0.1, -1.0])) == -1.0


def test_max_drawdown_counts_initial_capital_as_a_peak():
    # Immediate 10% loss, then recovery: drawdown is -10%, not 0%.
    assert max_drawdown(_series([-0.1, 0.2])) == pytest.approx(-0.1)


def test_max_drawdown_peak_to_trough():
    r = _series([0.10, -0.20, 0.05, -0.10])
    wealth = np.cumprod(1 + r.to_numpy())
    expected = (wealth / np.maximum.accumulate(np.r_[1, wealth])[1:] - 1).min()
    assert max_drawdown(r) == pytest.approx(expected)
    assert drawdown_series(r).iloc[0] == 0.0


def test_sharpe_of_constant_returns_is_zero_not_infinite():
    assert sharpe_ratio(_series([0.001] * 50)) == 0.0


def test_sharpe_matches_definition():
    rng = np.random.default_rng(1)
    r = _series(rng.normal(0.0005, 0.01, 1000))
    rf = 0.02
    daily_rf = (1 + rf) ** (1 / TRADING_DAYS) - 1
    expected = (r - daily_rf).mean() / r.std() * np.sqrt(TRADING_DAYS)
    assert sharpe_ratio(r, rf) == pytest.approx(expected)


def test_sortino_ignores_upside_volatility():
    up_spiky = _series([0.0, 0.05, 0.0, 0.05, -0.01] * 20)
    assert sortino_ratio(up_spiky) > sharpe_ratio(up_spiky)


def test_compute_metrics_turnover_and_cost_are_annualised():
    r = _series([0.0] * 366)  # exactly one leap year of calendar days
    turnover = pd.Series(0.0, index=r.index)
    turnover.iloc[[10, 100]] = [1.0, 1.0]
    costs = turnover * 0.0015
    m = compute_metrics(r, turnover, costs)
    assert m.turnover == pytest.approx(2.0 / (365 / 365.25))
    assert m.cost_drag == pytest.approx(0.003 / (365 / 365.25))
    assert m.calmar == 0.0


def test_compute_metrics_rejects_empty_series():
    with pytest.raises(ValueError):
        compute_metrics(pd.Series(dtype=float))


def test_calendar_year_returns_compound_within_year():
    r = pd.Series([0.1, 0.1, -0.5], index=pd.DatetimeIndex(["2020-03-01", "2020-06-01", "2021-01-05"]))
    out = calendar_year_returns(r)
    assert out[2020] == pytest.approx(0.21)
    assert out[2021] == pytest.approx(-0.5)
