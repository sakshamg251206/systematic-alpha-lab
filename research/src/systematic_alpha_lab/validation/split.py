"""In-sample vs out-of-sample comparison."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from ..backtest.metrics import PerformanceMetrics, compute_metrics


@dataclass(frozen=True)
class SplitResult:
    in_sample: PerformanceMetrics
    out_of_sample: PerformanceMetrics

    @property
    def sharpe_retained(self) -> float | None:
        """OOS Sharpe as a fraction of IS Sharpe (None when IS Sharpe <= 0)."""
        if self.in_sample.sharpe <= 0:
            return None
        return self.out_of_sample.sharpe / self.in_sample.sharpe


def train_test_split(
    returns: pd.Series,
    turnover: pd.Series,
    costs: pd.Series,
    train_end: str,
    test_start: str,
    risk_free_rate: float,
) -> SplitResult:
    is_mask = returns.index <= pd.Timestamp(train_end)
    oos_mask = returns.index >= pd.Timestamp(test_start)
    if not is_mask.any() or not oos_mask.any():
        raise ValueError("Train/test split leaves an empty period; check validation.yaml dates")
    return SplitResult(
        in_sample=compute_metrics(returns[is_mask], turnover, costs, risk_free_rate),
        out_of_sample=compute_metrics(returns[oos_mask], turnover, costs, risk_free_rate),
    )
