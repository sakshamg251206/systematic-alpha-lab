import numpy as np
import pandas as pd
from typing import Tuple, Dict

from .momentum_ts import compute_ts_momentum
from .momentum_cs import compute_cs_momentum_weights
from .reversal_st import compute_st_reversal_weights
from .momentum_vol import compute_vol_scaled_momentum_weights


def compute_ensemble_weights(
    prices: pd.DataFrame,
    lag: int = 1
) -> Tuple[pd.DataFrame, Dict[str, pd.DataFrame]]:
    """
    Equal-Weight Signal Ensemble Strategy.
    
    Averages position weights from all 4 base strategies:
    1. Time-Series Momentum
    2. Cross-Sectional Momentum
    3. Short-Term Reversal
    4. Volatility-Scaled Momentum
    
    Parameters
    ----------
    prices : pd.DataFrame
        Wide price matrix (index: Date, columns: Tickers).
    lag : int
        Execution lag in trading days (default 1).
        
    Returns
    -------
    Tuple[pd.DataFrame, Dict[str, pd.DataFrame]]
        - ensemble_weights: Equal-weighted average of position weights across 4 strategies at t+lag.
        - individual_weights: Dictionary of weight DataFrames per component strategy.
    """
    _, _, w_ts = compute_ts_momentum(prices, lookback=252, lag=lag)
    _, w_cs = compute_cs_momentum_weights(prices, lookback=252, top_quantile=0.20, lag=lag)
    _, w_rev = compute_st_reversal_weights(prices, lookback=5, bottom_quantile=0.20, lag=lag)
    _, w_vol = compute_vol_scaled_momentum_weights(prices, ts_lookback=252, vol_lookback=20, lag=lag)
    
    individual_weights = {
        "ts_momentum": w_ts,
        "cs_momentum": w_cs,
        "st_reversal": w_rev,
        "vol_scaled_momentum": w_vol
    }
    
    # Average portfolio weight across 4 strategies
    ensemble_weights = (w_ts + w_cs + w_rev + w_vol) / 4.0
    
    # Ensure pre-inception prices get 0 weight
    ensemble_weights[prices.isna()] = 0.0
    
    return ensemble_weights, individual_weights
