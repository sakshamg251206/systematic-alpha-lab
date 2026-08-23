import numpy as np
import pandas as pd
from typing import Optional


def compute_equal_weights(
    selection_mask: pd.DataFrame,
    cash_ticker: str = "BIL"
) -> pd.DataFrame:
    """
    Equal-weight portfolio allocation scheme with cash fallback.

    Parameters
    ----------
    selection_mask : pd.DataFrame
        Binary or boolean matrix (dates x tickers) where 1/True indicates asset inclusion.
    cash_ticker : str
        Ticker symbol to allocate cash fallback (default 'BIL').

    Returns
    -------
    pd.DataFrame
        Normalized portfolio weight matrix (rows sum to 1.0).
    """
    mask = selection_mask.astype(float)
    counts = mask.sum(axis=1)
    
    # Equal weight allocation among selected active assets
    weights = mask.div(counts.replace(0, np.nan), axis=0).fillna(0.0)
    
    # Cash fallback logic
    if cash_ticker in weights.columns:
        unallocated = 1.0 - weights.sum(axis=1)
        unallocated = unallocated.clip(lower=0.0)
        weights[cash_ticker] = weights[cash_ticker] + unallocated

    return weights


def compute_inverse_volatility_weights(
    prices: pd.DataFrame,
    selection_mask: pd.DataFrame,
    vol_window: int = 20,
    cash_ticker: str = "BIL"
) -> pd.DataFrame:
    """
    Inverse-volatility weighted portfolio scheme with cash fallback.

    Parameters
    ----------
    prices : pd.DataFrame
        Wide price DataFrame (dates x tickers).
    selection_mask : pd.DataFrame
        Binary/boolean selection matrix.
    vol_window : int
        Rolling window (days) for realized volatility.
    cash_ticker : str
        Cash fallback ticker symbol.

    Returns
    -------
    pd.DataFrame
        Normalized weight matrix proportional to inverse volatility (rows sum to 1.0).
    """
    returns = prices.pct_change(fill_method=None)
    rolling_vol = returns.rolling(window=vol_window, min_periods=vol_window).std()
    
    # Inverse vol for selected assets
    mask = selection_mask.astype(float)
    inv_vol = (1.0 / rolling_vol.replace(0, np.nan)) * mask
    inv_vol = inv_vol.fillna(0.0)
    
    sum_inv_vol = inv_vol.sum(axis=1).replace(0, np.nan)
    weights = inv_vol.div(sum_inv_vol, axis=0).fillna(0.0)
    
    # Cash fallback
    if cash_ticker in weights.columns:
        unallocated = (1.0 - weights.sum(axis=1)).clip(lower=0.0)
        weights[cash_ticker] = weights[cash_ticker] + unallocated
        
    return weights


def apply_cash_fallback(
    weights: pd.DataFrame,
    cash_ticker: str = "BIL"
) -> pd.DataFrame:
    """Ensure any unallocated portfolio weight is assigned to cash_ticker."""
    adjusted = weights.copy()
    if cash_ticker in adjusted.columns:
        current_sums = adjusted.sum(axis=1)
        unallocated = (1.0 - current_sums).clip(lower=0.0)
        adjusted[cash_ticker] = adjusted[cash_ticker] + unallocated
    return adjusted
