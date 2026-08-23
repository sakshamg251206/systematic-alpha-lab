import numpy as np
import pandas as pd
from typing import Dict, List, Tuple

from systematic_alpha_lab.signals.momentum_ts import compute_ts_momentum
from systematic_alpha_lab.signals.momentum_cs import compute_cs_momentum_weights
from systematic_alpha_lab.portfolio.rebalance import get_month_end_dates, compute_turnover
from systematic_alpha_lab.backtest.engine import run_backtest


def apply_custom_rebalance_freq(
    raw_weights: pd.DataFrame,
    freq: str = "monthly",
    lag: int = 1
) -> pd.DataFrame:
    """Apply monthly, quarterly, or annual rebalancing calendar."""
    s = pd.Series(raw_weights.index, index=raw_weights.index)
    
    if freq == "monthly":
        rebal_dates = s.groupby([s.dt.year, s.dt.month]).max()
    elif freq == "quarterly":
        rebal_dates = s.groupby([s.dt.year, s.dt.quarter]).max()
    elif freq == "annual":
        rebal_dates = s.groupby(s.dt.year).max()
    else:
        raise ValueError(f"Unsupported rebalance frequency: {freq}")
        
    rebal_idx = pd.DatetimeIndex(rebal_dates.values)
    rebal_weights = raw_weights.loc[raw_weights.index.intersection(rebal_idx)]
    daily_rebal = rebal_weights.reindex(raw_weights.index).ffill().fillna(0.0)
    
    # 1-day execution lag
    return daily_rebal.shift(lag).fillna(0.0)


def evaluate_parameter_robustness(
    prices: pd.DataFrame,
    lookbacks: List[int] = [126, 252, 378], # 6M, 12M, 18M
    frequencies: List[str] = ["monthly", "quarterly", "annual"],
    cost_bps: float = 10.0
) -> pd.DataFrame:
    """
    Evaluates signal performance across parameter grids (lookback windows & rebalance frequencies).

    Returns
    -------
    pd.DataFrame
        Table of parameter combinations, Sharpe ratio, CAGR, Max Drawdown, and Turnover.
    """
    results = []

    for lb in lookbacks:
        _, _, raw_w = compute_ts_momentum(prices, lookback=lb, lag=1)

        for freq in frequencies:
            exec_w = apply_custom_rebalance_freq(raw_w, freq=freq, lag=1)
            bt_df, metrics = run_backtest(prices=prices, weights=exec_w, cost_bps=cost_bps)

            results.append({
                "lookback_days": lb,
                "lookback_months": int(round(lb / 21.0)),
                "rebalance_freq": freq,
                "sharpe_ratio": metrics.get("Sharpe Ratio", 0.0),
                "cagr_pct": metrics.get("CAGR (%)", 0.0),
                "max_drawdown_pct": metrics.get("Max Drawdown (%)", 0.0),
                "annualized_turnover_pct": metrics.get("Annualized Turnover (%)", 0.0)
            })

    return pd.DataFrame(results)
