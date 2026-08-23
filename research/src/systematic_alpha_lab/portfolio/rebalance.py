import numpy as np
import pandas as pd
from typing import Tuple, List, Optional


def get_month_end_dates(dates: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Extract month-end trading dates from a DatetimeIndex calendar."""
    s = pd.Series(dates, index=dates)
    month_end_dates = s.groupby([s.dt.year, s.dt.month]).max()
    return pd.DatetimeIndex(month_end_dates.values)


def apply_monthly_rebalance(
    daily_weights: pd.DataFrame,
    lag: int = 1
) -> Tuple[pd.DataFrame, pd.Series]:
    """
    Applies monthly rebalancing and 1-day execution lag.
    
    Positions decided on the last trading day of month t take effect on the 
    first trading day of month t+1 (via lag=1) and remain constant until the next month.
    
    Parameters
    ----------
    daily_weights : pd.DataFrame
        Raw daily strategy weights computed on signal dates.
    lag : int
        Execution lag in trading days (default 1).

    Returns
    -------
    Tuple[pd.DataFrame, pd.Series]
        - rebalanced_weights: Positions held daily (dates x tickers).
        - turnover: Daily turnover series (sum of absolute weight changes).
    """
    month_ends = get_month_end_dates(daily_weights.index)
    
    # Filter weights to month-end signal dates only
    month_end_weights = daily_weights.loc[daily_weights.index.intersection(month_ends)]
    
    # Forward-fill month-end weights across all daily trading dates
    rebalanced_daily = month_end_weights.reindex(daily_weights.index).ffill().fillna(0.0)
    
    # Apply execution lag (1 day)
    executed_weights = rebalanced_daily.shift(lag).fillna(0.0)
    
    # Compute turnover = sum of absolute weight changes
    weight_changes = executed_weights.diff().abs().fillna(0.0)
    turnover = weight_changes.sum(axis=1)
    
    return executed_weights, turnover


def compute_turnover(weights: pd.DataFrame) -> pd.Series:
    """Compute daily turnover = sum of absolute weight changes across assets."""
    diffs = weights.diff().abs().fillna(0.0)
    return diffs.sum(axis=1)
