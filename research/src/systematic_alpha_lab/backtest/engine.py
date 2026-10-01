"""Event-driven daily portfolio simulator.

Timeline for a signal computed at the close of day ``d``::

    close d          close d+lag              close d+lag+1 ...
    signal known --> trade at close price --> new weights earn returns

Between trades, holdings drift with prices (no implicit free daily
rebalancing). Transaction costs are charged on traded notional:
``cost = sum(|w_target - w_drifted|) * bps / 10_000``.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class BacktestResult:
    nav: pd.Series  # portfolio value at each close
    returns: pd.Series  # daily net return
    gross_returns: pd.Series  # daily return before costs
    turnover: pd.Series  # traded notional as a fraction of NAV
    costs: pd.Series  # cost as a fraction of NAV
    weights: pd.DataFrame  # post-trade weights at each close

    def to_frame(self) -> pd.DataFrame:
        return pd.DataFrame(
            {
                "nav": self.nav,
                "net_return": self.returns,
                "gross_return": self.gross_returns,
                "turnover": self.turnover,
                "cost": self.costs,
            }
        )


def run_backtest(
    prices: pd.DataFrame,
    schedule: pd.DataFrame,
    *,
    evaluation_start: pd.Timestamp | str,
    cost_bps: float,
    lag: int = 1,
    initial_capital: float = 100_000.0,
) -> BacktestResult:
    """Simulate a long-only portfolio.

    Parameters
    ----------
    prices:
        Aligned price matrix for the whole universe (NaN before inception).
    schedule:
        Target weights indexed by *signal* date. Each row is executed ``lag``
        trading days later. Columns must be a subset of ``prices.columns``.
    evaluation_start:
        First day of the simulation. The portfolio starts in cash.
    """
    if lag < 0:
        raise ValueError("lag must be non-negative")
    if cost_bps < 0:
        raise ValueError("cost_bps must be non-negative")
    unknown = set(schedule.columns) - set(prices.columns)
    if unknown:
        raise ValueError(f"Schedule references tickers missing from prices: {sorted(unknown)}")

    targets = schedule.reindex(columns=prices.columns, fill_value=0.0).fillna(0.0)
    if (targets.to_numpy() < -1e-12).any():
        raise ValueError("Target weights must be non-negative (long-only)")
    if (targets.sum(axis=1) > 1.0 + 1e-9).any():
        raise ValueError("Target weights must sum to at most 1.0 (no leverage)")

    index = prices.index
    start_pos = int(index.searchsorted(pd.Timestamp(evaluation_start)))
    if start_pos >= len(index):
        raise ValueError("evaluation_start is after the last price date")

    # Map each signal date to the bar on which it executes.
    executions: dict[int, np.ndarray] = {}
    for signal_date, row in targets.iterrows():
        pos = index.get_indexer([signal_date])[0]
        if pos < 0:
            raise ValueError(f"Signal date {signal_date} is not a trading day in prices")
        exec_pos = pos + lag
        if start_pos <= exec_pos < len(index):
            executions[exec_pos] = row.to_numpy(dtype=float)

    asset_returns = prices.pct_change(fill_method=None).fillna(0.0).to_numpy()
    has_price = prices.notna().to_numpy()
    n_bars = len(index) - start_pos
    n_assets = prices.shape[1]
    cost_rate = cost_bps / 10_000.0

    nav = np.empty(n_bars)
    net = np.empty(n_bars)
    gross = np.empty(n_bars)
    turnover = np.zeros(n_bars)
    costs = np.zeros(n_bars)
    held = np.empty((n_bars, n_assets))

    w = np.zeros(n_assets)
    value = float(initial_capital)
    for k in range(n_bars):
        i = start_pos + k
        r = asset_returns[i] if k > 0 else np.zeros(n_assets)
        g = float(w @ r)
        if w.any():
            w = w * (1.0 + r) / (1.0 + g)

        tc = 0.0
        if i in executions:
            target = executions[i]
            if (target[~has_price[i]] > 0).any():
                missing = prices.columns[(target > 0) & ~has_price[i]].tolist()
                raise ValueError(f"{index[i].date()}: target weight on unpriced assets {missing}")
            turnover[k] = float(np.abs(target - w).sum())
            tc = turnover[k] * cost_rate
            w = target.copy()

        gross[k] = g
        costs[k] = tc
        net[k] = (1.0 + g) * (1.0 - tc) - 1.0
        value *= 1.0 + net[k]
        nav[k] = value
        held[k] = w

    dates = index[start_pos:]
    return BacktestResult(
        nav=pd.Series(nav, index=dates, name="nav"),
        returns=pd.Series(net, index=dates, name="net_return"),
        gross_returns=pd.Series(gross, index=dates, name="gross_return"),
        turnover=pd.Series(turnover, index=dates, name="turnover"),
        costs=pd.Series(costs, index=dates, name="cost"),
        weights=pd.DataFrame(held, index=dates, columns=prices.columns),
    )
