"""Passive reference portfolios built from configuration."""

from __future__ import annotations

import pandas as pd

from ..config import BenchmarkConfig
from ..portfolio import build_schedule


def benchmark_schedule(
    bench: BenchmarkConfig,
    prices: pd.DataFrame,
    risky_tickers: list[str],
    frequency: str,
    evaluation_start: pd.Timestamp,
    lag: int,
) -> pd.DataFrame:
    """Signal-date schedule of target weights for a benchmark."""
    if bench.equal_weight_risky:
        risky = prices[risky_tickers].notna().astype(float)
        target = risky.div(risky.sum(axis=1).where(lambda s: s > 0), axis=0).fillna(0.0)
    else:
        target = pd.DataFrame(0.0, index=prices.index, columns=list(bench.weights))
        for ticker, weight in bench.weights.items():
            target[ticker] = weight

    schedule = build_schedule(target, frequency, evaluation_start, lag)
    if not bench.rebalance:
        schedule = schedule.iloc[:1]  # buy once and hold
    return schedule
