import numpy as np
import pandas as pd
import pytest

from systematic_alpha_lab.signals import (
    STRATEGIES,
    compute_target_weights,
    ensemble,
    momentum_cs,
    momentum_ts,
    momentum_vol,
    reversal_st,
)
from systematic_alpha_lab.signals.base import select_extreme, trailing_return

SIGNALS = {
    "momentum_ts": lambda p: momentum_ts(p, lookback_days=60),
    "momentum_cs": lambda p: momentum_cs(p, lookback_days=60, top_fraction=0.25),
    "reversal_st": lambda p: reversal_st(p, lookback_days=5, bottom_fraction=0.25),
    "momentum_vol": lambda p: momentum_vol(p, lookback_days=60, vol_lookback_days=20),
}


@pytest.mark.parametrize("name", SIGNALS)
def test_weights_are_long_only_and_unlevered(prices, name):
    w = SIGNALS[name](prices)
    assert (w >= 0).all().all()
    assert (w.sum(axis=1) <= 1.0 + 1e-12).all()
    assert not w.isna().any().any()


@pytest.mark.parametrize("name", SIGNALS)
def test_no_lookahead(prices, name):
    """Changing prices after day t must not change weights up to day t."""
    t = 400
    shocked = prices.copy()
    shocked.iloc[t + 1 :] *= np.linspace(0.3, 3.0, len(shocked) - t - 1)[:, None]
    base = SIGNALS[name](prices)
    after = SIGNALS[name](shocked)
    pd.testing.assert_frame_equal(base.iloc[: t + 1], after.iloc[: t + 1])


@pytest.mark.parametrize("name", SIGNALS)
def test_unpriced_assets_get_zero_weight(prices, name):
    late = prices.copy()
    late.iloc[:300, 0] = np.nan  # first asset "launches" on day 300
    w = SIGNALS[name](late)
    assert (w.iloc[:300, 0] == 0).all()


def test_trailing_return_matches_formula(prices):
    r = trailing_return(prices, 20, skip=5)
    expected = prices.iloc[100 - 5] / prices.iloc[100 - 20] - 1
    pd.testing.assert_series_equal(r.iloc[100], expected, check_names=False)
    assert r.iloc[:20].isna().all().all()


def test_trailing_return_validates_arguments(prices):
    with pytest.raises(ValueError):
        trailing_return(prices, 0)
    with pytest.raises(ValueError):
        trailing_return(prices, 10, skip=10)


def test_select_extreme_picks_ceil_fraction_with_minimum_one():
    scores = pd.DataFrame([[1.0, 4.0, 3.0, 2.0, np.nan]], columns=list("ABCDE"))
    top = select_extreme(scores, 0.25, highest=True)  # ceil(0.25 * 4) = 1
    assert top.iloc[0].tolist() == [False, True, False, False, False]
    bottom = select_extreme(scores, 0.5, highest=False)  # ceil(0.5 * 4) = 2
    assert bottom.iloc[0].tolist() == [True, False, False, True, False]
    tiny = select_extreme(scores, 0.01, highest=True)
    assert tiny.iloc[0].sum() == 1


def test_momentum_ts_goes_to_cash_when_everything_falls():
    idx = pd.bdate_range("2020-01-01", periods=80)
    falling = pd.DataFrame({"A": np.linspace(100, 50, 80), "B": np.linspace(80, 40, 80)}, index=idx)
    w = momentum_ts(falling, lookback_days=20)
    assert (w.iloc[20:].sum(axis=1) == 0).all()


def test_momentum_ts_equal_weights_winners():
    idx = pd.bdate_range("2020-01-01", periods=40)
    p = pd.DataFrame(
        {"UP1": np.linspace(100, 120, 40), "UP2": np.linspace(50, 70, 40), "DOWN": np.linspace(90, 60, 40)},
        index=idx,
    )
    row = momentum_ts(p, lookback_days=20).iloc[-1]
    assert row.to_dict() == pytest.approx({"UP1": 0.5, "UP2": 0.5, "DOWN": 0.0})


def test_momentum_cs_holds_the_strongest():
    idx = pd.bdate_range("2020-01-01", periods=40)
    p = pd.DataFrame(
        {t: np.linspace(100, 100 + g, 40) for t, g in zip("ABCD", [5, 30, 10, -5], strict=True)}, index=idx
    )
    row = momentum_cs(p, lookback_days=20, top_fraction=0.25).iloc[-1]
    assert row["B"] == pytest.approx(1.0)


def test_reversal_holds_the_weakest():
    idx = pd.bdate_range("2020-01-01", periods=20)
    p = pd.DataFrame(
        {t: np.linspace(100, 100 + g, 20) for t, g in zip("ABCD", [5, 30, 10, -8], strict=True)}, index=idx
    )
    row = reversal_st(p, lookback_days=5, bottom_fraction=0.25).iloc[-1]
    assert row["D"] == pytest.approx(1.0)


def test_momentum_vol_weights_are_inverse_volatility():
    rng = np.random.default_rng(0)
    idx = pd.bdate_range("2020-01-01", periods=120)
    calm = 100 * np.exp(np.cumsum(0.002 + rng.normal(0, 0.005, 120)))
    wild = 100 * np.exp(np.cumsum(0.002 + rng.normal(0, 0.02, 120)))
    p = pd.DataFrame({"CALM": calm, "WILD": wild}, index=idx)
    w = momentum_vol(p, lookback_days=60, vol_lookback_days=20).iloc[-1]
    vol = p.pct_change().iloc[-20:].std()
    expected = (1 / vol) / (1 / vol).sum()
    if (p.iloc[-1] / p.iloc[-61] - 1 > 0).all():
        assert w.to_dict() == pytest.approx(expected.to_dict())
    assert w["CALM"] > w["WILD"]


def test_ensemble_is_the_average():
    idx = pd.bdate_range("2020-01-01", periods=2)
    a = pd.DataFrame({"X": [1.0, 0.0], "Y": [0.0, 0.0]}, index=idx)
    b = pd.DataFrame({"X": [0.0, 0.0], "Y": [1.0, 0.5]}, index=idx)
    out = ensemble([a, b])
    assert out.loc[idx[0]].tolist() == [0.5, 0.5]
    assert out.loc[idx[1]].tolist() == [0.0, 0.25]


def test_registry_covers_all_strategies(prices, real_config):
    assert set(STRATEGIES) == set(real_config.strategies)
    for key in STRATEGIES:
        params = {
            k: {kk: (60 if kk == "lookback_days" and vv > 60 else vv) for kk, vv in v.items()}
            for k, v in real_config.strategies.items()
        }
        w = compute_target_weights(key, prices, params)
        assert w.shape == prices.shape


def test_unknown_strategy_raises(prices):
    with pytest.raises(KeyError):
        compute_target_weights("Nope", prices, {})
