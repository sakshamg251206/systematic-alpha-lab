"""Stress tests over historical crisis windows."""

from __future__ import annotations

import pandas as pd

from ..backtest.metrics import max_drawdown, wealth_index


def crisis_performance(returns: pd.Series, windows: dict[str, tuple[str, str]]) -> list[dict]:
    """Return, drawdown and recovery for each crisis window.

    ``recovery_days`` counts trading days from the lowest point inside the
    window until the portfolio regains its pre-crisis high-water mark (which
    may be after the window ends). ``None`` means it had not recovered by the
    end of the data.
    """
    wealth = wealth_index(returns)
    high_water = wealth.cummax().clip(lower=1.0)
    rows = []
    for name, (start, end) in windows.items():
        mask = (returns.index >= pd.Timestamp(start)) & (returns.index <= pd.Timestamp(end))
        window = returns[mask]
        if window.empty:
            continue

        first_pos = returns.index.get_loc(window.index[0])
        pre_peak = float(high_water.iloc[first_pos - 1]) if first_pos > 0 else 1.0
        window_wealth = wealth[mask]
        trough_date = window_wealth.idxmin()

        if float(window_wealth.min()) >= pre_peak - 1e-12:
            recovery_days: int | None = 0
        else:
            after = wealth[wealth.index > trough_date]
            recovered = after[after >= pre_peak - 1e-12]
            recovery_days = (
                int(returns.index.get_loc(recovered.index[0]) - returns.index.get_loc(trough_date))
                if not recovered.empty
                else None
            )

        rows.append(
            {
                "name": name,
                "start": start,
                "end": end,
                "total_return": float((1.0 + window).prod() - 1.0),
                "max_drawdown": max_drawdown(window),
                "recovery_days": recovery_days,
            }
        )
    return rows
