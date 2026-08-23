import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple

from systematic_alpha_lab.backtest.engine import run_backtest
from systematic_alpha_lab.backtest.metrics import calculate_sharpe_ratio, calculate_cagr, calculate_max_drawdown


def evaluate_train_test_split(
    prices: pd.DataFrame,
    weights: pd.DataFrame,
    train_end: str = "2016-12-31",
    test_start: str = "2017-01-01",
    cost_bps: float = 10.0
) -> Dict[str, Any]:
    """
    Perform In-Sample (Train: 2006-2016) vs Out-of-Sample (Test: 2017+) validation split.

    Parameters
    ----------
    prices : pd.DataFrame
        Wide price matrix.
    weights : pd.DataFrame
        Strategy position weights matrix.
    train_end : str
        End date of training period (default 2016-12-31).
    test_start : str
        Start date of test period (default 2017-01-01).
    cost_bps : float
        Transaction cost in basis points.

    Returns
    -------
    Dict[str, Any]
        Dictionary containing IS metrics, OOS metrics, and performance decay ratio.
    """
    # Execute full backtest
    full_bt_df, _ = run_backtest(prices=prices, weights=weights, cost_bps=cost_bps)
    full_bt_df.index = pd.to_datetime(full_bt_df["date"])

    # Split into IS and OOS
    is_mask = full_bt_df.index <= pd.to_datetime(train_end)
    oos_mask = full_bt_df.index >= pd.to_datetime(test_start)

    is_df = full_bt_df[is_mask]
    oos_df = full_bt_df[oos_mask]

    is_sharpe = calculate_sharpe_ratio(is_df["returns"])
    is_cagr = calculate_cagr(is_df["nav"])
    is_max_dd = calculate_max_drawdown(is_df["nav"])

    oos_sharpe = calculate_sharpe_ratio(oos_df["returns"])
    oos_cagr = calculate_cagr(oos_df["nav"])
    oos_max_dd = calculate_max_drawdown(oos_df["nav"])

    # Decay ratio: OOS Sharpe / IS Sharpe (clipped if IS Sharpe <= 0)
    sharpe_decay = (oos_sharpe / is_sharpe) if is_sharpe > 0 else 0.0

    return {
        "train_period": f"{is_df['date'].iloc[0]} to {is_df['date'].iloc[-1]}",
        "test_period": f"{oos_df['date'].iloc[0]} to {oos_df['date'].iloc[-1]}",
        "is_sharpe": round(is_sharpe, 3),
        "is_cagr_pct": round(is_cagr * 100, 2),
        "is_max_dd_pct": round(is_max_dd * 100, 2),
        "oos_sharpe": round(oos_sharpe, 3),
        "oos_cagr_pct": round(oos_cagr * 100, 2),
        "oos_max_dd_pct": round(oos_max_dd * 100, 2),
        "sharpe_decay": round(sharpe_decay, 3)
    }
