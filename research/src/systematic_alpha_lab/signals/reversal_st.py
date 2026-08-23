import numpy as np
import pandas as pd
from typing import Tuple


def compute_st_reversal_weights(
    prices: pd.DataFrame,
    lookback: int = 5,
    bottom_quantile: float = 0.20,
    lag: int = 1
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Short-Term Reversal Strategy.
    
    Buys the bottom quintile of assets based on 5-day return (mean-reversion bounce bet).
    
    Parameters
    ----------
    prices : pd.DataFrame
        Wide price matrix (index: Date, columns: Tickers).
    lookback : int
        Lookback window in trading days (default 5 days).
    bottom_quantile : float
        Bottom fraction of assets to select (default 0.20 for bottom quintile).
    lag : int
        Execution lag in trading days (default 1).
        
    Returns
    -------
    Tuple[pd.DataFrame, pd.DataFrame]
        - lagged_signals: Trailing 5-day returns through time t (shifted by lag).
        - portfolio_weights: Equal-weight positions for bottom quintile assets at time t+lag (sum to 1.0 or 0.0).
    """
    returns_5d = prices.pct_change(lookback, fill_method=None)
    
    # Calculate cross-sectional percentile ranks on date t (0.0 to 1.0)
    ranks = returns_5d.rank(axis=1, pct=True, ascending=True)
    
    valid_counts = returns_5d.notna().sum(axis=1)
    effective_bottom_fraction = np.maximum(bottom_quantile, 1.0 / valid_counts.replace(0, np.nan))
    
    raw_selection = ranks.le(effective_bottom_fraction, axis=0).astype(float)
    raw_selection[returns_5d.isna()] = 0.0
    
    counts = raw_selection.sum(axis=1).replace(0, np.nan)
    raw_weights = raw_selection.div(counts, axis=0).fillna(0.0)
    
    portfolio_weights = raw_weights.shift(lag).fillna(0.0)
    portfolio_weights[prices.isna()] = 0.0
    
    lagged_signals = returns_5d.shift(lag)
    return lagged_signals, portfolio_weights
