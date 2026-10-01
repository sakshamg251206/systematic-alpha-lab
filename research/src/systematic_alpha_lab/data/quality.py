"""Sanity checks on aligned price data, run before any backtest."""

from __future__ import annotations

import pandas as pd

from .loader import DataError


def check_price_quality(
    prices: pd.DataFrame,
    max_abs_daily_return: float = 0.40,
) -> list[str]:
    """Validate an aligned price matrix.

    Raises :class:`DataError` for problems that would silently corrupt a
    backtest (non-positive prices, an unsorted calendar). Returns a list of
    human-readable warnings for suspicious single-day jumps.
    """
    if not prices.index.is_monotonic_increasing:
        raise DataError("Price index is not sorted in time")
    if prices.index.has_duplicates:
        raise DataError("Price index contains duplicate dates")

    non_positive = (prices <= 0).sum()
    bad = non_positive[non_positive > 0]
    if not bad.empty:
        raise DataError(f"Non-positive prices found: {bad.to_dict()}")

    warnings: list[str] = []
    returns = prices.pct_change(fill_method=None)
    for ticker in prices.columns:
        jumps = returns[ticker][returns[ticker].abs() > max_abs_daily_return]
        for date, value in jumps.items():
            warnings.append(f"{ticker}: {value:+.1%} move on {date.date()} exceeds {max_abs_daily_return:.0%}")

    return warnings
