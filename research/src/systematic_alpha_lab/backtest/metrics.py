import numpy as np
import pandas as pd
from typing import Dict, Any, Optional


def calculate_cagr(nav_series: pd.Series) -> float:
    """Compute Compound Annual Growth Rate (CAGR)."""
    nav = nav_series.dropna()
    if len(nav) < 2 or nav.iloc[0] <= 0:
        return 0.0
    total_days = len(nav)
    years = total_days / 252.0
    total_return = (nav.iloc[-1] / nav.iloc[0])
    if total_return <= 0:
        return -1.0
    return float((total_return ** (1.0 / years)) - 1.0)


def calculate_annualized_volatility(returns_series: pd.Series) -> float:
    """Compute Annualized Volatility."""
    clean_rets = returns_series.dropna()
    if len(clean_rets) == 0:
        return 0.0
    return float(clean_rets.std() * np.sqrt(252))


def calculate_sharpe_ratio(returns_series: pd.Series, risk_free_rate: float = 0.02) -> float:
    """Compute Annualized Sharpe Ratio."""
    clean_rets = returns_series.dropna()
    if len(clean_rets) == 0:
        return 0.0
    ann_vol = clean_rets.std() * np.sqrt(252)
    if ann_vol == 0:
        return 0.0
    rf_daily = risk_free_rate / 252.0
    excess_mean = (clean_rets - rf_daily).mean() * 252
    return float(excess_mean / ann_vol)


def calculate_max_drawdown(nav_series: pd.Series) -> float:
    """Compute Maximum Drawdown as a negative percentage fraction."""
    nav = nav_series.dropna()
    if len(nav) == 0:
        return 0.0
    peak = nav.cummax()
    drawdown = (nav - peak) / peak
    return float(drawdown.min())


def calculate_annualized_turnover(turnover_series: pd.Series) -> float:
    """Compute Annualized Turnover (% portfolio value traded per year)."""
    clean_t = turnover_series.dropna()
    if len(clean_t) == 0:
        return 0.0
    return float(clean_t.mean() * 252.0)


def compute_all_metrics(
    nav_series: pd.Series,
    returns_series: pd.Series,
    turnover_series: pd.Series,
    risk_free_rate: float = 0.02
) -> Dict[str, float]:
    """Compute all key performance metrics in a single dictionary."""
    cagr = calculate_cagr(nav_series)
    vol = calculate_annualized_volatility(returns_series)
    sharpe = calculate_sharpe_ratio(returns_series, risk_free_rate=risk_free_rate)
    max_dd = calculate_max_drawdown(nav_series)
    turnover = calculate_annualized_turnover(turnover_series)
    total_ret = float((nav_series.iloc[-1] / nav_series.iloc[0]) - 1.0) if len(nav_series) > 0 else 0.0

    return {
        "Total Return (%)": round(total_ret * 100, 2),
        "CAGR (%)": round(cagr * 100, 2),
        "Ann. Volatility (%)": round(vol * 100, 2),
        "Sharpe Ratio": round(sharpe, 3),
        "Max Drawdown (%)": round(max_dd * 100, 2),
        "Annualized Turnover (%)": round(turnover * 100, 2)
    }


def compare_to_benchmarks(
    strategy_metrics: Dict[str, Dict[str, float]],
    benchmark_metrics: Dict[str, Dict[str, float]]
) -> pd.DataFrame:
    """Combine strategy metrics and benchmark metrics into a comparative DataFrame."""
    combined = {}
    combined.update(strategy_metrics)
    combined.update(benchmark_metrics)
    return pd.DataFrame(combined).T
