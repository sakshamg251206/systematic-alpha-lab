"""Performance statistics computed from a daily net-return series.

All rates are decimals (0.05 == 5%). Drawdowns are negative numbers.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd

TRADING_DAYS = 252


@dataclass(frozen=True)
class PerformanceMetrics:
    start: str
    end: str
    years: float
    total_return: float
    cagr: float
    volatility: float
    sharpe: float
    sortino: float
    max_drawdown: float
    calmar: float
    turnover: float  # portfolio value traded per year (x)
    cost_drag: float  # annual return lost to transaction costs

    def to_dict(self) -> dict[str, float | str]:
        return asdict(self)


def years_between(index: pd.DatetimeIndex) -> float:
    """Calendar length of a daily series in years (floored at one trading day)."""
    if len(index) == 0:
        return 0.0
    return max((index[-1] - index[0]).days / 365.25, 1.0 / TRADING_DAYS)


def wealth_index(returns: pd.Series) -> pd.Series:
    return (1.0 + returns.fillna(0.0)).cumprod()


def drawdown_series(returns: pd.Series) -> pd.Series:
    wealth = wealth_index(returns)
    peak = np.maximum(wealth.cummax(), 1.0)  # the starting capital is the first peak
    return wealth / peak - 1.0


def cagr(returns: pd.Series) -> float:
    r = returns.dropna()
    if r.empty:
        return 0.0
    growth = float((1.0 + r).prod())
    if growth <= 0:
        return -1.0
    return growth ** (1.0 / years_between(r.index)) - 1.0


def annualized_volatility(returns: pd.Series) -> float:
    r = returns.dropna()
    return float(r.std(ddof=1) * np.sqrt(TRADING_DAYS)) if len(r) > 1 else 0.0


def _daily_rf(risk_free_rate: float) -> float:
    return (1.0 + risk_free_rate) ** (1.0 / TRADING_DAYS) - 1.0


def sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.0) -> float:
    r = returns.dropna()
    if len(r) < 2:
        return 0.0
    std = r.std(ddof=1)
    if not np.isfinite(std) or std < 1e-12:
        return 0.0
    excess = r - _daily_rf(risk_free_rate)
    return float(excess.mean() / std * np.sqrt(TRADING_DAYS))


def sortino_ratio(returns: pd.Series, risk_free_rate: float = 0.0) -> float:
    r = returns.dropna()
    if len(r) < 2:
        return 0.0
    excess = r - _daily_rf(risk_free_rate)
    downside = np.sqrt((np.minimum(excess, 0.0) ** 2).mean())
    if downside < 1e-12:
        return 0.0
    return float(excess.mean() / downside * np.sqrt(TRADING_DAYS))


def max_drawdown(returns: pd.Series) -> float:
    r = returns.dropna()
    return float(drawdown_series(r).min()) if not r.empty else 0.0


def compute_metrics(
    returns: pd.Series,
    turnover: pd.Series | None = None,
    costs: pd.Series | None = None,
    risk_free_rate: float = 0.0,
) -> PerformanceMetrics:
    r = returns.dropna()
    if r.empty:
        raise ValueError("Cannot compute metrics on an empty return series")
    years = years_between(r.index)
    growth = float((1.0 + r).prod())
    c = cagr(r)
    mdd = max_drawdown(r)
    return PerformanceMetrics(
        start=r.index[0].strftime("%Y-%m-%d"),
        end=r.index[-1].strftime("%Y-%m-%d"),
        years=years,
        total_return=growth - 1.0,
        cagr=c,
        volatility=annualized_volatility(r),
        sharpe=sharpe_ratio(r, risk_free_rate),
        sortino=sortino_ratio(r, risk_free_rate),
        max_drawdown=mdd,
        calmar=c / abs(mdd) if mdd < 0 else 0.0,
        turnover=float(turnover.loc[r.index].sum() / years) if turnover is not None else 0.0,
        cost_drag=float(costs.loc[r.index].sum() / years) if costs is not None else 0.0,
    )


def calendar_year_returns(returns: pd.Series) -> pd.Series:
    r = returns.dropna()
    return (1.0 + r).groupby(r.index.year).prod() - 1.0
