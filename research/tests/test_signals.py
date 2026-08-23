import numpy as np
import pandas as pd
import pytest

from research.data.fetcher import fetch_universe_data, get_aligned_dataset
from research.signals import (
    TimeSeriesMomentum,
    RSIMeanReversion,
    CrossSectionalMomentum,
    VolatilityScaledTrend,
    MACrossover
)


@pytest.fixture(scope="module")
def prices():
    univ_data = fetch_universe_data(force_reload=False)
    aligned_prices, _ = get_aligned_dataset(univ_data, universe_start_date="2006-01-03")
    return aligned_prices


def test_all_5_signals_generation(prices):
    """Verify all 5 signals run on 15 ETFs and preserve pre-inception NaNs."""
    signals_dict = {
        "TS_Momentum": TimeSeriesMomentum({"lookback_days": 252, "skip_recent_days": 21}),
        "RSI_Reversion": RSIMeanReversion({"rsi_period": 14, "oversold": 35, "overbought": 65}),
        "CS_Momentum": CrossSectionalMomentum({"lookback_days": 126}),
        "Vol_Scaled_Trend": VolatilityScaledTrend({"fast_ma": 50, "slow_ma": 200}),
        "MA_Crossover": MACrossover({"fast_period": 20, "slow_period": 100})
    }

    for sig_name, sig_obj in signals_dict.items():
        sig_matrix = sig_obj.generate_signals(prices)
        
        # Matrix shape match
        assert sig_matrix.shape == prices.shape, f"Shape mismatch in signal {sig_name}"
        
        # HYG pre-inception (2006-01-03) MUST be NaN
        assert np.isnan(sig_matrix.loc["2006-01-03", "HYG"]), f"Signal {sig_name} failed pre-inception NaN check for HYG"

        # Check non-empty valid values post inception
        valid_count = sig_matrix["SPY"].dropna().count()
        assert valid_count > 4000, f"Signal {sig_name} produced too few valid signals for SPY"
