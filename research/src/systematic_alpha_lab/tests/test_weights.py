import numpy as np
import pandas as pd
import pytest

from systematic_alpha_lab.signals.momentum_ts import compute_ts_momentum
from systematic_alpha_lab.signals.momentum_cs import compute_cs_momentum_weights
from systematic_alpha_lab.signals.reversal_st import compute_st_reversal_weights
from systematic_alpha_lab.signals.momentum_vol import compute_vol_scaled_momentum_weights
from systematic_alpha_lab.signals.ensemble import compute_ensemble_weights


@pytest.fixture
def market_prices():
    """Create 300 days of market prices with one late-inception asset."""
    dates = pd.date_range("2020-01-01", periods=300, freq="D")
    np.random.seed(123)

    p1 = 100.0 * np.exp(np.cumsum(np.random.normal(0.001, 0.01, 300)))
    p2 = 100.0 * np.exp(np.cumsum(np.random.normal(-0.001, 0.015, 300))) # Downtrend
    p3 = 100.0 * np.exp(np.cumsum(np.random.normal(0.0005, 0.012, 300)))
    
    # Late entry asset starting at t=100
    p4 = np.full(300, np.nan)
    p4[100:] = 50.0 * np.exp(np.cumsum(np.random.normal(0.002, 0.02, 200)))

    return pd.DataFrame({
        "A1": p1,
        "A2": p2,
        "A3": p3,
        "A4": p4
    }, index=dates)


def test_ts_momentum_weights_properties(market_prices):
    """Test TS momentum weights non-negativity, sum <= 1.0, and pre-inception zeroing."""
    _, _, weights = compute_ts_momentum(market_prices, lookback=252, lag=1)

    # Weights non-negative
    assert (weights >= 0.0).all().all()

    # Portfolio weight sum per day <= 1.0001
    row_sums = weights.sum(axis=1)
    assert (row_sums <= 1.0001).all()

    # Pre-inception asset A4 before day 101 MUST be 0
    assert (weights.iloc[:101]["A4"] == 0.0).all()


def test_cs_momentum_weights_properties(market_prices):
    """Test CS momentum weights top quintile equal weighting."""
    _, weights = compute_cs_momentum_weights(market_prices, lookback=252, top_quantile=0.20, lag=lag) if 'lag' in locals() else compute_cs_momentum_weights(market_prices, lookback=252, top_quantile=0.20, lag=1)

    assert (weights >= 0.0).all().all()
    row_sums = weights.sum(axis=1)
    
    # Valid days sum to 1.0 (or 0.0 before lookback)
    for date, s in row_sums.items():
        assert pytest.approx(s, abs=1e-5) == 1.0 or pytest.approx(s, abs=1e-5) == 0.0


def test_reversal_st_weights_properties(market_prices):
    """Test ST Reversal weights bottom quintile equal weighting."""
    _, weights = compute_st_reversal_weights(market_prices, lookback=5, bottom_quantile=0.20, lag=1)

    assert (weights >= 0.0).all().all()
    row_sums = weights.sum(axis=1)

    # After day 6 (5-day lookback + 1 lag), weights sum to 1.0
    valid_sums = row_sums.iloc[7:]
    assert (valid_sums.round(5) == 1.0).all()


def test_vol_scaled_momentum_weights_normalization(market_prices):
    """Test Volatility-Scaled Momentum normalizes valid weights to 1.0."""
    _, weights = compute_vol_scaled_momentum_weights(market_prices, ts_lookback=252, vol_lookback=20, lag=1)

    assert (weights >= 0.0).all().all()
    row_sums = weights.sum(axis=1)

    for s in row_sums:
        assert pytest.approx(s, abs=1e-5) == 1.0 or pytest.approx(s, abs=1e-5) == 0.0


def test_ensemble_weights_sum(market_prices):
    """Test Ensemble weights sum <= 1.0 and cash fallback behavior."""
    ensemble_w, indiv_w = compute_ensemble_weights(market_prices, lag=1)

    assert "ts_momentum" in indiv_w
    assert "cs_momentum" in indiv_w
    assert "st_reversal" in indiv_w
    assert "vol_scaled_momentum" in indiv_w

    assert (ensemble_w >= 0.0).all().all()
    row_sums = ensemble_w.sum(axis=1)
    assert (row_sums <= 1.0001).all()


def test_all_downtrend_cash_fallback():
    """Test cash fallback when all assets are in downtrend (all 12m returns negative)."""
    dates = pd.date_range("2020-01-01", periods=300, freq="D")
    prices_down = pd.DataFrame({
        "X1": 100.0 * np.exp(-0.005 * np.arange(300)),
        "X2": 50.0 * np.exp(-0.004 * np.arange(300))
    }, index=dates)

    _, _, weights_ts = compute_ts_momentum(prices_down, lookback=252, lag=1)
    _, weights_vol = compute_vol_scaled_momentum_weights(prices_down, ts_lookback=252, vol_lookback=20, lag=1)

    # After day 253, all 12m returns are negative, so weights MUST be 0.0 (100% cash fallback)
    assert (weights_ts.iloc[254:] == 0.0).all().all()
    assert (weights_vol.iloc[254:] == 0.0).all().all()
