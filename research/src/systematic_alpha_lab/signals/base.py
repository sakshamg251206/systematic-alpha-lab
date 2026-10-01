"""Shared building blocks for signal construction.

Contract for every strategy function::

    weights = strategy(prices, **params)

* ``prices`` is the aligned price matrix of the *risky* universe.
* The row for date ``t`` may only use prices up to and including ``t``
  (look-ahead is prevented here; the execution lag is applied later by the
  backtest engine).
* Weights are long-only, sum to at most 1.0 per row, and are 0.0 wherever the
  asset has no price yet. Any unallocated weight is moved to cash downstream.
"""

from __future__ import annotations

import math

import pandas as pd


def trailing_return(prices: pd.DataFrame, lookback: int, skip: int = 0) -> pd.DataFrame:
    """Return from ``t - lookback`` to ``t - skip`` (NaN until enough history)."""
    if lookback <= 0:
        raise ValueError("lookback must be positive")
    if not 0 <= skip < lookback:
        raise ValueError("skip must be in [0, lookback)")
    end = prices.shift(skip)
    start = prices.shift(lookback)
    return end / start - 1.0


def equal_weight(mask: pd.DataFrame) -> pd.DataFrame:
    """Equal weights across ``True`` cells of each row (all-zero rows stay zero)."""
    selected = mask.astype(float)
    counts = selected.sum(axis=1)
    return selected.div(counts.where(counts > 0), axis=0).fillna(0.0)


def select_extreme(scores: pd.DataFrame, fraction: float, highest: bool) -> pd.DataFrame:
    """Boolean mask of the top (or bottom) ``fraction`` of assets per row.

    At least one asset is selected whenever a row has any valid score; the
    count is ``ceil(fraction * n_valid)``. Ties are broken by column order so
    results are deterministic.
    """
    if not 0 < fraction <= 1:
        raise ValueError("fraction must be in (0, 1]")
    ranks = scores.rank(axis=1, ascending=not highest, method="first")
    n_valid = scores.notna().sum(axis=1)
    n_select = n_valid.apply(lambda n: max(1, math.ceil(fraction * n)) if n > 0 else 0)
    return ranks.le(n_select, axis=0) & scores.notna()


def zero_where_unpriced(weights: pd.DataFrame, prices: pd.DataFrame) -> pd.DataFrame:
    return weights.where(prices.notna(), 0.0).fillna(0.0)
