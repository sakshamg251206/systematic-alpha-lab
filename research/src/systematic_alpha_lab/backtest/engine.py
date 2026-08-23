import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple, Optional

from .costs import calculate_transaction_costs, calculate_net_returns
from .metrics import compute_all_metrics


def run_backtest(
    prices: pd.DataFrame,
    weights: pd.DataFrame,
    initial_capital: float = 100000.0,
    cost_bps: float = 10.0,
    risk_free_rate: float = 0.02
) -> Tuple[pd.DataFrame, Dict[str, float]]:
    """
    Core Backtest Engine Loop.

    For each date:
    - Calculates gross asset returns: sum(w_i * r_i)
    - Computes turnover: sum(|w_{i,t} - w_{i,t-1}|)
    - Applies transaction costs: turnover * (cost_bps / 10000)
    - Computes net returns and compounds NAV equity curve

    Parameters
    ----------
    prices : pd.DataFrame
        Wide asset price DataFrame (index: Date, columns: Tickers).
    weights : pd.DataFrame
        Wide position weights DataFrame (index: Date, columns: Tickers).
    initial_capital : float
        Starting portfolio cash balance (default 100,000).
    cost_bps : float
        Transaction cost in basis points (default 10 bps).
    risk_free_rate : float
        Annual risk-free rate assumption (default 0.02).

    Returns
    -------
    Tuple[pd.DataFrame, Dict[str, float]]
        - backtest_df: DataFrame with columns ['date', 'nav', 'returns', 'turnover', 'costs']
        - metrics_dict: Quantitative performance metrics dictionary
    """
    # Align dates
    common_idx = prices.index.intersection(weights.index)
    prices = prices.loc[common_idx]
    weights = weights.loc[common_idx]

    # Daily asset returns
    asset_returns = prices.pct_change(fill_method=None).fillna(0.0)

    # Gross portfolio return at date t = sum(w_t * r_t)
    gross_returns = (weights * asset_returns).sum(axis=1)

    # Daily turnover = sum of absolute weight changes
    turnover = weights.diff().abs().fillna(0.0).sum(axis=1)

    # Net returns after transaction cost deduction
    net_returns, costs = calculate_net_returns(gross_returns, turnover, bps=cost_bps)

    # Compounding NAV equity curve
    nav = initial_capital * (1.0 + net_returns).cumprod()

    # Construct backtest output DataFrame
    backtest_df = pd.DataFrame({
        "date": common_idx,
        "nav": nav.values,
        "returns": net_returns.values,
        "turnover": turnover.values,
        "costs": costs.values
    }, index=common_idx)

    # Calculate metrics
    metrics = compute_all_metrics(
        nav_series=nav,
        returns_series=net_returns,
        turnover_series=turnover,
        risk_free_rate=risk_free_rate
    )

    return backtest_df, metrics
