import numpy as np
import pandas as pd
import pytest

from systematic_alpha_lab.signals.momentum_ts import compute_ts_momentum
from systematic_alpha_lab.signals.momentum_cs import compute_cs_momentum_weights
from systematic_alpha_lab.signals.reversal_st import compute_st_reversal_weights
from systematic_alpha_lab.signals.momentum_vol import compute_vol_scaled_momentum_weights
from systematic_alpha_lab.signals.ensemble import compute_ensemble_weights


@pytest.fixture
def synthetic_prices():
    """Create 300 days of synthetic price series for 4 assets."""
    dates = pd.date_range("2020-01-01", periods=300, freq="D")
    np.random.seed(42)
    p1 = 100.0 * np.exp(np.cumsum(np.random.normal(0.0005, 0.01, 300)))
    p2 = 50.0 * np.exp(np.cumsum(np.random.normal(0.0002, 0.015, 300)))
    p3 = 200.0 * np.exp(np.cumsum(np.random.normal(-0.0001, 0.008, 300)))
    p4 = 75.0 * np.exp(np.cumsum(np.random.normal(0.0008, 0.02, 300)))
    
    df = pd.DataFrame({
        "ASSET1": p1,
        "ASSET2": p2,
        "ASSET3": p3,
        "ASSET4": p4
    }, index=dates)
    return df


def test_ts_momentum_signal_lag(synthetic_prices):
    """Verify modifying price at date T does not alter position weight at date T."""
    target_idx = 260
    target_date = synthetic_prices.index[target_idx]

    prices_orig = synthetic_prices.copy()
    prices_mod = synthetic_prices.copy()
    
    # Modify prices at target_date (day T)
    prices_mod.loc[target_date, :] = prices_mod.loc[target_date, :] * 5.0

    _, _, weights_orig = compute_ts_momentum(prices_orig, lookback=252, lag=1)
    _, _, weights_mod = compute_ts_momentum(prices_mod, lookback=252, lag=1)

    # Position at target_date (day T) is decided at T-1, so modifying day T price MUST NOT change weight at T
    pd.testing.assert_series_equal(
        weights_orig.loc[target_date],
        weights_mod.loc[target_date],
        check_names=False
    )


def test_cs_momentum_signal_lag(synthetic_prices):
    """Verify 1-day execution lag in Cross-Sectional Momentum."""
    target_idx = 260
    target_date = synthetic_prices.index[target_idx]

    prices_orig = synthetic_prices.copy()
    prices_mod = synthetic_prices.copy()
    prices_mod.loc[target_date, "ASSET1"] = 99999.0

    _, weights_orig = compute_cs_momentum_weights(prices_orig, lookback=252, lag=1)
    _, weights_mod = compute_cs_momentum_weights(prices_mod, lookback=252, lag=1)

    pd.testing.assert_series_equal(
        weights_orig.loc[target_date],
        weights_mod.loc[target_date],
        check_names=False
    )


def test_reversal_st_signal_lag(synthetic_prices):
    """Verify 1-day execution lag in Short-Term Reversal."""
    target_idx = 50
    target_date = synthetic_prices.index[target_idx]

    prices_orig = synthetic_prices.copy()
    prices_mod = synthetic_prices.copy()
    prices_mod.loc[target_date, "ASSET2"] = 1.0

    _, weights_orig = compute_st_reversal_weights(prices_orig, lookback=5, lag=1)
    _, weights_mod = compute_st_reversal_weights(prices_mod, lookback=5, lag=1)

    pd.testing.assert_series_equal(
        weights_orig.loc[target_date],
        weights_mod.loc[target_date],
        check_names=False
    )


def test_vol_scaled_momentum_lag(synthetic_prices):
    """Verify 1-day execution lag in Volatility-Scaled Momentum."""
    target_idx = 260
    target_date = synthetic_prices.index[target_idx]

    prices_orig = synthetic_prices.copy()
    prices_mod = synthetic_prices.copy()
    prices_mod.loc[target_date, :] = prices_mod.loc[target_date, :] * 0.1

    _, weights_orig = compute_vol_scaled_momentum_weights(prices_orig, ts_lookback=252, vol_lookback=20, lag=1)
    _, weights_mod = compute_vol_scaled_momentum_weights(prices_mod, ts_lookback=252, vol_lookback=20, lag=1)

    pd.testing.assert_series_equal(
        weights_orig.loc[target_date],
        weights_mod.loc[target_date],
        check_names=False
    )


def test_ensemble_signal_lag(synthetic_prices):
    """Verify 1-day execution lag in Ensemble strategy."""
    target_idx = 260
    target_date = synthetic_prices.index[target_idx]

    prices_orig = synthetic_prices.copy()
    prices_mod = synthetic_prices.copy()
    prices_mod.loc[target_date, "ASSET4"] = 10000.0

    weights_orig, _ = compute_ensemble_weights(prices_orig, lag=1)
    weights_mod, _ = compute_ensemble_weights(prices_mod, lag=1)

    pd.testing.assert_series_equal(
        weights_orig.loc[target_date],
        weights_mod.loc[target_date],
        check_names=False
    )
