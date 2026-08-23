import numpy as np
import pandas as pd
from typing import Dict, Tuple, Optional, Any

from .engine import run_backtest


def generate_spy_benchmark_weights(prices: pd.DataFrame) -> pd.DataFrame:
    """SPY 100% Buy-and-Hold Benchmark weights."""
    weights = pd.DataFrame(0.0, index=prices.index, columns=prices.columns)
    if "SPY" in weights.columns:
        weights["SPY"] = 1.0
    return weights


def generate_60_40_benchmark_weights(prices: pd.DataFrame) -> pd.DataFrame:
    """
    60/40 Benchmark (60% SPY, 40% IEF).
    If IEF is not available (pre-inception), allocates remaining 40% to BIL or SPY.
    """
    weights = pd.DataFrame(0.0, index=prices.index, columns=prices.columns)
    has_spy = "SPY" in weights.columns
    has_ief = "IEF" in weights.columns
    
    if has_spy and has_ief:
        weights["SPY"] = 0.60
        weights["IEF"] = 0.40
    elif has_spy:
        weights["SPY"] = 1.00
    return weights


def generate_equal_weight_benchmark_weights(prices: pd.DataFrame) -> pd.DataFrame:
    """Equal-Weight Universe Benchmark (1/N across active non-null ETFs)."""
    valid_mask = prices.notna().astype(float)
    active_counts = valid_mask.sum(axis=1).replace(0, np.nan)
    weights = valid_mask.div(active_counts, axis=0).fillna(0.0)
    return weights


def generate_cash_benchmark_weights(prices: pd.DataFrame, cash_ticker: str = "BIL") -> pd.DataFrame:
    """Cash T-Bill Benchmark weights (100% BIL / SHV)."""
    weights = pd.DataFrame(0.0, index=prices.index, columns=prices.columns)
    target_cash = cash_ticker if cash_ticker in weights.columns else ("SHV" if "SHV" in weights.columns else None)
    if target_cash:
        weights[target_cash] = 1.0
    return weights


def run_all_benchmarks(
    prices: pd.DataFrame,
    initial_capital: float = 100000.0,
    cost_bps: float = 0.0
) -> Dict[str, Dict[str, Any]]:
    """
    Run backtest for all 4 standard benchmark portfolios.

    Returns
    -------
    Dict[str, Dict[str, Any]]
        Dictionary mapping benchmark_name -> {'df': backtest_df, 'metrics': metrics_dict, 'weights': weights}
    """
    bm_weights_map = {
        "SPY_Buy_Hold": generate_spy_benchmark_weights(prices),
        "Portfolio_60_40": generate_60_40_benchmark_weights(prices),
        "Equal_Weight_Universe": generate_equal_weight_benchmark_weights(prices),
        "Cash_BIL": generate_cash_benchmark_weights(prices, cash_ticker="BIL")
    }

    results = {}
    for bm_name, w_df in bm_weights_map.items():
        bt_df, metrics = run_backtest(
            prices=prices,
            weights=w_df,
            initial_capital=initial_capital,
            cost_bps=cost_bps
        )
        results[bm_name] = {
            "df": bt_df,
            "metrics": metrics,
            "weights": w_df
        }

    return results
