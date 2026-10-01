import numpy as np
import pandas as pd
import pytest

from systematic_alpha_lab.backtest import run_backtest
from systematic_alpha_lab.portfolio import apply_cash_fallback, build_schedule, rebalance_dates


def _prices(a, b=None):
    idx = pd.bdate_range("2021-01-04", periods=len(a))
    data = {"A": a} if b is None else {"A": a, "B": b}
    return pd.DataFrame(data, index=idx, dtype=float)


def test_buy_and_hold_matches_price_return_minus_entry_cost():
    p = _prices([100, 101, 103, 99, 110])
    schedule = pd.DataFrame({"A": [1.0]}, index=[p.index[0]])
    res = run_backtest(p, schedule, evaluation_start=p.index[1], cost_bps=10, lag=1, initial_capital=1000)
    # Trade at close of day 1 (price 101), then ride to 110.
    expected = 1000 * (1 - 0.001) * 110 / 101
    assert res.nav.iloc[-1] == pytest.approx(expected)
    assert res.turnover.sum() == pytest.approx(1.0)


def test_execution_lag_delays_exposure():
    p = _prices([100, 100, 120, 120])
    schedule = pd.DataFrame({"A": [1.0]}, index=[p.index[0]])
    lag1 = run_backtest(p, schedule, evaluation_start=p.index[0], cost_bps=0, lag=1, initial_capital=1)
    lag2 = run_backtest(p, schedule, evaluation_start=p.index[0], cost_bps=0, lag=2, initial_capital=1)
    # With lag 1 we own A at the close of day 1 and capture the +20% on day 2.
    assert lag1.nav.iloc[-1] == pytest.approx(1.2)
    # With lag 2 we buy at the close of day 2, after the jump.
    assert lag2.nav.iloc[-1] == pytest.approx(1.0)


def test_signal_day_return_is_never_captured():
    """A position decided on day t can never earn day t's (or t+1's, with lag 1) return."""
    p = _prices([100, 150, 150, 150])
    schedule = pd.DataFrame({"A": [1.0]}, index=[p.index[1]])  # signal at close of the jump day
    res = run_backtest(p, schedule, evaluation_start=p.index[0], cost_bps=0, lag=1, initial_capital=1)
    assert res.nav.iloc[-1] == pytest.approx(1.0)


def test_weights_drift_between_rebalances():
    p = _prices([100, 100, 200, 200], [100, 100, 100, 100])
    schedule = pd.DataFrame({"A": [0.5], "B": [0.5]}, index=[p.index[0]])
    res = run_backtest(p, schedule, evaluation_start=p.index[1], cost_bps=0, lag=1, initial_capital=1)
    # After A doubles, the drifted mix is 2/3 A, 1/3 B.
    assert res.weights.iloc[-1]["A"] == pytest.approx(2 / 3)
    assert res.nav.iloc[-1] == pytest.approx(1.5)


def test_rebalance_turnover_measures_drifted_weights():
    p = _prices([100, 100, 200, 200, 200], [100, 100, 100, 100, 100])
    schedule = pd.DataFrame({"A": [0.5, 0.5], "B": [0.5, 0.5]}, index=[p.index[0], p.index[2]])
    res = run_backtest(p, schedule, evaluation_start=p.index[1], cost_bps=0, lag=1, initial_capital=1)
    # Rebalance on day 3 from (2/3, 1/3) back to (1/2, 1/2): turnover = 1/6 + 1/6.
    assert res.turnover.iloc[2] == pytest.approx(1 / 3)


def test_uninvested_weight_earns_nothing():
    p = _prices([100, 100, 110])
    schedule = pd.DataFrame({"A": [0.5]}, index=[p.index[0]])
    res = run_backtest(p, schedule, evaluation_start=p.index[0], cost_bps=0, lag=1, initial_capital=1)
    assert res.nav.iloc[-1] == pytest.approx(1.05)


def test_costs_reduce_returns_proportionally():
    p = _prices(list(np.linspace(100, 120, 30)))
    dates = p.index[::5]
    schedule = pd.DataFrame({"A": [1.0, 0.0] * (len(dates) // 2) + [1.0] * (len(dates) % 2)}, index=dates)
    free = run_backtest(p, schedule, evaluation_start=p.index[1], cost_bps=0)
    costly = run_backtest(p, schedule, evaluation_start=p.index[1], cost_bps=50)
    assert costly.nav.iloc[-1] < free.nav.iloc[-1]
    assert costly.costs.sum() == pytest.approx(costly.turnover.sum() * 0.005)


@pytest.mark.parametrize(
    "weights, message",
    [({"A": [1.5]}, "at most 1.0"), ({"A": [-0.2]}, "non-negative"), ({"Z": [1.0]}, "missing from prices")],
)
def test_invalid_schedules_are_rejected(weights, message):
    p = _prices([100, 101, 102])
    with pytest.raises(ValueError, match=message):
        run_backtest(p, pd.DataFrame(weights, index=[p.index[0]]), evaluation_start=p.index[0], cost_bps=0)


def test_trading_an_unpriced_asset_is_an_error():
    p = _prices([100, 101, 102], [np.nan, np.nan, 50])
    schedule = pd.DataFrame({"A": [0.0], "B": [1.0]}, index=[p.index[0]])
    with pytest.raises(ValueError, match="unpriced"):
        run_backtest(p, schedule, evaluation_start=p.index[0], cost_bps=0, lag=1)


def test_rebalance_dates_are_period_ends_excluding_partial_last_period():
    idx = pd.bdate_range("2021-01-01", "2021-04-15")
    monthly = rebalance_dates(idx, "monthly")
    assert [d.strftime("%Y-%m-%d") for d in monthly] == ["2021-01-29", "2021-02-26", "2021-03-31"]
    assert len(rebalance_dates(idx, "quarterly")) == 1
    with pytest.raises(ValueError):
        rebalance_dates(idx, "weekly")


def test_build_schedule_adds_initial_trade_before_start():
    idx = pd.bdate_range("2021-01-01", "2021-06-30")
    target = pd.DataFrame({"A": 1.0}, index=idx)
    start = pd.Timestamp("2021-03-10")
    sched = build_schedule(target, "monthly", start, lag=1)
    assert sched.index[0] == idx[idx.searchsorted(start) - 1]
    assert pd.Timestamp("2021-03-31") in sched.index
    assert pd.Timestamp("2021-02-26") not in sched.index


def test_cash_fallback_uses_first_available_cash_asset():
    idx = pd.bdate_range("2021-01-01", periods=3)
    prices = pd.DataFrame({"A": [1.0, 1, 1], "BIL": [np.nan, 1, 1], "SHV": [1.0, 1, 1]}, index=idx)
    w = pd.DataFrame({"A": [0.25, 0.25, 1.0]}, index=idx)
    out = apply_cash_fallback(w, prices, ["BIL", "SHV"])
    assert out.loc[idx[0]].to_dict() == pytest.approx({"A": 0.25, "BIL": 0.0, "SHV": 0.75})
    assert out.loc[idx[1]].to_dict() == pytest.approx({"A": 0.25, "BIL": 0.75, "SHV": 0.0})
    assert out.loc[idx[2]].to_dict() == pytest.approx({"A": 1.0, "BIL": 0.0, "SHV": 0.0})
