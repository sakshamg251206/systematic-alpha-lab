import numpy as np
import pandas as pd
from typing import Tuple


def compute_vol_scaled_momentum_weights(
    prices: pd.DataFrame,
    ts_lookback: int = 252,
    vol_lookback: int = 20,
    lag: int = 1
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Volatility-Scaled Momentum Strategy.
    
    Filters assets with 12-month return > 0, scaling position weights by inverse 20-day realized volatility.
    Normalizes portfolio weight sum to 1.0 (or 0.0 for cash fallback).
    
    Parameters
    ----------
    prices : pd.DataFrame
        Wide price matrix (index: Date, columns: Tickers).
    ts_lookback : int
        Time-series momentum lookback window in days (default 252).
    vol_lookback : int
        Realized volatility window in days (default 20).
    lag : int
        Execution lag in trading days (default 1).
        
    Returns
    -------
    Tuple[pd.DataFrame, pd.DataFrame]
        - lagged_signals: Trailing 12-month returns through time t (shifted by lag).
        - portfolio_weights: Volatility-scaled normalized positions at time t+lag (sum to 1.0 or 0.0).
    """
    # 12-month trailing return at time t
    lookback_prices = prices.shift(ts_lookback)
    returns_12m = (prices - lookback_prices) / lookback_prices
    
    # Daily returns & 20-day realized volatility
    daily_returns = prices.pct_change(fill_method=None)
    vol_20d = daily_returns.rolling(vol_lookback, min_periods=vol_lookback).std()
    
    # Filter: 12m return > 0 and valid non-zero volatility
    valid_mask = (returns_12m > 0.0) & (vol_20d > 0.0) & (~vol_20d.isna())
    
    # Inverse volatility weight: 1 / sigma_20
    inv_vol = 1.0 / vol_20d.replace(0, np.nan)
    raw_weights = inv_vol.where(valid_mask, 0.0)
    
    # Normalize portfolio weights to sum to 1.0 per date
    total_raw_weight = raw_weights.sum(axis=1).replace(0, np.nan)
    norm_weights = raw_weights.div(total_raw_weight, axis=0).fillna(0.0)
    
    # Apply 1-day execution lag
    portfolio_weights = norm_weights.shift(lag).fillna(0.0)
    portfolio_weights[prices.isna()] = 0.0
    
    lagged_signals = returns_12m.shift(lag)
    return lagged_signals, portfolio_weights
