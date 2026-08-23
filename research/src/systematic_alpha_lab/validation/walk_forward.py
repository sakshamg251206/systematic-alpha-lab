import numpy as np
import pandas as pd
from typing import Dict, List, Any

from systematic_alpha_lab.backtest.engine import run_backtest
from systematic_alpha_lab.backtest.metrics import calculate_sharpe_ratio, calculate_cagr, calculate_max_drawdown


def run_walk_forward_analysis(
    prices: pd.DataFrame,
    weights: pd.DataFrame,
    initial_years: int = 5,
    cost_bps: float = 10.0
) -> pd.DataFrame:
    """
    Perform Expanding-Window Walk-Forward Validation.

    Evaluates signal stability across expanding multi-year horizons (e.g., 5Y, 6Y, 7Y...).

    Returns
    -------
    pd.DataFrame
        DataFrame with walk-forward windows, end dates, Sharpe ratio, CAGR, and Max Drawdown.
    """
    full_bt_df, _ = run_backtest(prices=prices, weights=weights, cost_bps=cost_bps)
    full_bt_df.index = pd.to_datetime(full_bt_df["date"])

    start_year = full_bt_df.index[0].year
    end_year = full_bt_df.index[-1].year

    records = []
    for cur_end_year in range(start_year + initial_years, end_year + 1):
        cutoff_date = pd.to_datetime(f"{cur_end_year}-12-31")
        sub_df = full_bt_df[full_bt_df.index <= cutoff_date]
        if sub_df.empty:
            continue

        sharpe = calculate_sharpe_ratio(sub_df["returns"])
        cagr = calculate_cagr(sub_df["nav"])
        max_dd = calculate_max_drawdown(sub_df["nav"])

        records.append({
            "window_end_year": cur_end_year,
            "total_bars": len(sub_df),
            "cutoff_date": sub_df["date"].iloc[-1],
            "sharpe_ratio": round(sharpe, 3),
            "cagr_pct": round(cagr * 100, 2),
            "max_drawdown_pct": round(max_dd * 100, 2)
        })

    return pd.DataFrame(records)
