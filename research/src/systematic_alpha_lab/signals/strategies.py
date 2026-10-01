"""The five strategies under test."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .base import equal_weight, select_extreme, trailing_return, zero_where_unpriced


def momentum_ts(prices: pd.DataFrame, lookback_days: int = 252, skip_days: int = 0) -> pd.DataFrame:
    """Time-series momentum: equal-weight every asset whose own trailing
    return is positive. If nothing qualifies the portfolio is fully in cash."""
    ret = trailing_return(prices, lookback_days, skip_days)
    return zero_where_unpriced(equal_weight(ret > 0.0), prices)


def momentum_cs(prices: pd.DataFrame, lookback_days: int = 252, top_fraction: float = 0.20) -> pd.DataFrame:
    """Cross-sectional momentum: equal-weight the top ``top_fraction`` of
    assets ranked by trailing return (always fully invested once warmed up)."""
    ret = trailing_return(prices, lookback_days)
    return zero_where_unpriced(equal_weight(select_extreme(ret, top_fraction, highest=True)), prices)


def reversal_st(prices: pd.DataFrame, lookback_days: int = 5, bottom_fraction: float = 0.20) -> pd.DataFrame:
    """Short-term reversal: equal-weight the bottom ``bottom_fraction`` of
    assets ranked by trailing (one-week) return, betting on a rebound."""
    ret = trailing_return(prices, lookback_days)
    return zero_where_unpriced(equal_weight(select_extreme(ret, bottom_fraction, highest=False)), prices)


def momentum_vol(prices: pd.DataFrame, lookback_days: int = 252, vol_lookback_days: int = 20) -> pd.DataFrame:
    """Volatility-scaled momentum: hold assets with positive trailing return,
    weighted in proportion to 1 / realised volatility so each contributes a
    similar amount of risk."""
    ret = trailing_return(prices, lookback_days)
    daily = prices.pct_change(fill_method=None)
    vol = daily.rolling(vol_lookback_days, min_periods=vol_lookback_days).std()
    eligible = (ret > 0.0) & (vol > 0.0)
    raw = (1.0 / vol).where(eligible, 0.0).replace([np.inf, -np.inf], 0.0).fillna(0.0)
    total = raw.sum(axis=1)
    weights = raw.div(total.where(total > 0), axis=0).fillna(0.0)
    return zero_where_unpriced(weights, prices)


def ensemble(component_weights: list[pd.DataFrame]) -> pd.DataFrame:
    """Equal-weight blend of the component strategies' target weights."""
    if not component_weights:
        raise ValueError("ensemble needs at least one component")
    total = sum(component_weights[1:], component_weights[0].copy())
    return total / len(component_weights)
