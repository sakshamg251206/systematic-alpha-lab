"""Turning daily target weights into a rebalance schedule."""

from __future__ import annotations

from collections.abc import Sequence

import pandas as pd

_PERIOD_KEYS = {
    "monthly": lambda idx: [idx.year, idx.month],
    "quarterly": lambda idx: [idx.year, idx.quarter],
    "annual": lambda idx: [idx.year],
}


def rebalance_dates(index: pd.DatetimeIndex, frequency: str) -> pd.DatetimeIndex:
    """Last trading day of each period in ``index``.

    The final (possibly incomplete) period is excluded: its "last" day is just
    the last day of data, not a true period end.
    """
    if frequency not in _PERIOD_KEYS:
        raise ValueError(f"Unsupported rebalance frequency: {frequency}")
    dates = pd.Series(index, index=index)
    ends = dates.groupby(_PERIOD_KEYS[frequency](index)).max()
    ends = pd.DatetimeIndex(ends.values).sort_values()
    return ends[:-1] if len(ends) > 1 else ends


def apply_cash_fallback(
    weights: pd.DataFrame,
    prices: pd.DataFrame,
    cash_preference: Sequence[str],
) -> pd.DataFrame:
    """Move each row's unallocated weight (1 - sum) into the first cash ETF
    that has a price on that date. If none exists yet, the remainder stays
    uninvested (earning 0%)."""
    out = weights.reindex(columns=prices.columns, fill_value=0.0).copy()
    unallocated = (1.0 - out.sum(axis=1)).clip(lower=0.0)
    assigned = pd.Series(False, index=out.index)
    for ticker in cash_preference:
        if ticker not in prices.columns:
            continue
        available = prices[ticker].reindex(out.index).notna() & ~assigned
        out.loc[available, ticker] += unallocated[available]
        assigned |= available
    return out


def build_schedule(
    target_weights: pd.DataFrame,
    frequency: str,
    evaluation_start: pd.Timestamp,
    lag: int,
) -> pd.DataFrame:
    """Rows of ``target_weights`` on which the portfolio trades.

    Includes every period-end signal date whose trade executes on or after
    ``evaluation_start`` plus one initial signal date (``lag`` bars before the
    start) so every portfolio is invested from the first evaluation day.
    """
    index = target_weights.index
    start_pos = index.searchsorted(evaluation_start)
    if start_pos - lag < 0:
        raise ValueError("Not enough history before evaluation_start for the execution lag")
    initial = index[start_pos - lag]
    dates = rebalance_dates(index, frequency)
    dates = dates[dates >= initial].union(pd.DatetimeIndex([initial]))
    return target_weights.loc[dates]
