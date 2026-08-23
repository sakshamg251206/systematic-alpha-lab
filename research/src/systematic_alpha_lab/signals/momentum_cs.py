import numpy as np
import pandas as pd
from typing import Tuple


def compute_cs_momentum_weights(
    prices: pd.DataFrame,
    lookback: int = 252,
    top_quantile: float = 0.20,
    lag: int = 1
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Cross-Sectional Momentum Strategy.
    
    Ranks assets on date t by 12-month return and holds equal-weighted top quintile (top 20%).
    Handles small or large asset universes dynamically.
    
    Parameters
    ----------
    prices : pd.DataFrame
        Wide price matrix (index: Date, columns: Tickers).
    lookback : int
        Lookback window in trading days (default 252).
    top_quantile : float
        Top fraction of assets to select (default 0.20 for top quintile).
    lag : int
        Execution lag in trading days (default 1).
        
    Returns
    -------
    Tuple[pd.DataFrame, pd.DataFrame]
        - lagged_signals: Trailing 12-month returns through time t (shifted by lag).
        - portfolio_weights: Equal-weight positions for top quintile assets at time t+lag (sum to 1.0 or 0.0).
    """
    lookback_prices = prices.shift(lookback)
    returns_12m = (prices - lookback_prices) / lookback_prices
    
    # Calculate cross-sectional percentile ranks on date t (0.0 to 1.0)
    ranks = returns_12m.rank(axis=1, pct=True, ascending=True)
    
    valid_counts = returns_12m.notna().sum(axis=1)
    effective_top_fraction = np.maximum(top_quantile, 1.0 / valid_counts.replace(0, np.nan))
    cutoff = 1.0 - effective_top_fraction
    
    raw_selection = ranks.ge(cutoff, axis=0).astype(float)
    raw_selection[returns_12m.isna()] = 0.0
    
    counts = raw_selection.sum(axis=1).replace(0, np.nan)
    raw_weights = raw_selection.div(counts, axis=0).fillna(0.0)
    
    portfolio_weights = raw_weights.shift(lag).fillna(0.0)
    portfolio_weights[prices.isna()] = 0.0
    
    lagged_signals = returns_12m.shift(lag)
    return lagged_signals, portfolio_weights
