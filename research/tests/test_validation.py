import pandas as pd
import pytest

from systematic_alpha_lab.config import VerdictThresholds
from systematic_alpha_lab.validation import (
    classify,
    classify_regimes,
    crisis_performance,
    regime_performance,
    train_test_split,
)

T = VerdictThresholds(
    survive_min_sharpe=0.5,
    survive_min_cagr=0.02,
    survive_max_drawdown=0.25,
    survive_max_turnover=8.0,
    survive_min_oos_sharpe=0.3,
    reject_min_sharpe=0.4,
    reject_max_turnover=10.0,
    reject_min_oos_sharpe=0.2,
)
GOOD = dict(sharpe=0.8, cagr=0.08, max_drawdown=-0.15, turnover=3.0, oos_sharpe=0.6)


def test_verdict_survived_when_all_checks_pass():
    v = classify(**GOOD, t=T)
    assert v.status == "SURVIVED"
    assert all(c.passed for c in v.checks) and len(v.checks) == 5


@pytest.mark.parametrize(
    "override",
    [{"sharpe": 0.39}, {"turnover": 10.5}, {"oos_sharpe": 0.1}],
)
def test_verdict_rejected_on_any_hard_failure(override):
    v = classify(**{**GOOD, **override}, t=T)
    assert v.status == "REJECTED"
    assert len(v.reasons) == 1


@pytest.mark.parametrize(
    "override, failing",
    [
        ({"sharpe": 0.45}, "sharpe"),
        ({"cagr": 0.015}, "cagr"),
        ({"max_drawdown": -0.30}, "drawdown"),
        ({"turnover": 9.0}, "turnover"),
        ({"oos_sharpe": 0.25}, "oos_sharpe"),
    ],
)
def test_verdict_conditional_names_the_failed_check(override, failing):
    v = classify(**{**GOOD, **override}, t=T)
    assert v.status == "CONDITIONAL"
    assert [c.id for c in v.checks if not c.passed] == [failing]
    assert len(v.reasons) == 1


def test_verdict_boundaries_are_inclusive_where_documented():
    v = classify(sharpe=0.5, cagr=0.0201, max_drawdown=-0.2499, turnover=7.99, oos_sharpe=0.3, t=T)
    assert v.status == "SURVIVED"
    assert classify(**{**GOOD, "sharpe": 0.4}, t=T).status == "CONDITIONAL"


def test_train_test_split_partitions_the_series():
    idx = pd.bdate_range("2015-01-01", "2019-12-31")
    r = pd.Series(0.0005, index=idx)
    r[idx >= "2017-01-01"] = -0.0002
    zeros = pd.Series(0.0, index=idx)
    split = train_test_split(r, zeros, zeros, "2016-12-31", "2017-01-01", 0.0)
    assert split.in_sample.end <= "2016-12-31" < split.out_of_sample.start
    assert split.in_sample.cagr > 0 > split.out_of_sample.cagr


def test_train_test_split_rejects_empty_period():
    idx = pd.bdate_range("2015-01-01", periods=10)
    r = pd.Series(0.0, index=idx)
    with pytest.raises(ValueError):
        train_test_split(r, r, r, "2010-01-01", "2010-01-02", 0.0)


def test_sharpe_retained_is_none_when_in_sample_is_negative():
    idx = pd.bdate_range("2015-01-01", "2018-12-31")
    r = pd.Series(-0.0003, index=idx)
    r.iloc[::3] = 0.0001
    zeros = pd.Series(0.0, index=idx)
    split = train_test_split(r, zeros, zeros, "2016-12-31", "2017-01-01", 0.0)
    assert split.sharpe_retained is None


def test_regimes_are_complementary(real_config, price_factory):
    prices = price_factory(n_days=800, tickers=("SPY", "IEF"), start="2007-01-01")
    flags = classify_regimes(prices, real_config.validation)
    warm = flags.iloc[30:]
    assert (warm["high_vol"] ^ warm["low_vol"]).all()
    assert (warm["rising_rates"] ^ warm["falling_rates"]).all()
    assert (flags["recession"] ^ flags["expansion"]).all()
    assert flags.loc["2008-06-02", "recession"]

    returns = prices["SPY"].pct_change().fillna(0.0)
    rows = regime_performance(returns, flags, real_config.validation, 0.0)
    # Regimes that never occur (here: no high-volatility days) are omitted.
    assert {r["key"] for r in rows} <= set(flags.columns)
    assert "high_vol" not in {r["key"] for r in rows}
    by_key = {r["key"]: r for r in rows}
    assert by_key["recession"]["days"] + by_key["expansion"]["days"] == len(returns)


def test_crisis_recovery_measured_from_trough_to_previous_peak():
    idx = pd.bdate_range("2020-01-01", periods=8)
    #               peak   dip   trough  up    up    new high
    r = pd.Series([0.10, -0.10, -0.10, 0.05, 0.10, 0.10, 0.0, 0.0], index=idx)
    rows = crisis_performance(r, {"dip": (str(idx[1].date()), str(idx[2].date()))})
    (row,) = rows
    assert row["total_return"] == pytest.approx(0.9 * 0.9 - 1)
    assert row["max_drawdown"] == pytest.approx(0.9 * 0.9 - 1)
    # Wealth: 1.1, .99, .891, .936, 1.029, 1.132 -> regains 1.1 three days after the trough.
    assert row["recovery_days"] == 3


def test_crisis_without_recovery_reports_none():
    idx = pd.bdate_range("2020-01-01", periods=5)
    r = pd.Series([0.0, -0.2, 0.01, 0.01, 0.01], index=idx)
    (row,) = crisis_performance(r, {"crash": (str(idx[1].date()), str(idx[1].date()))})
    assert row["recovery_days"] is None


def test_crisis_window_outside_data_is_skipped():
    idx = pd.bdate_range("2020-01-01", periods=5)
    assert crisis_performance(pd.Series(0.0, index=idx), {"old": ("1999-01-01", "1999-12-31")}) == []
