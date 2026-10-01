"""Market-regime labels and per-regime performance.

Regimes are descriptive: each day is labelled using information available at
that day's close, and strategy returns are then grouped by label. They are not
used to make trading decisions.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from ..backtest.metrics import TRADING_DAYS, sharpe_ratio
from ..config import ValidationConfig


@dataclass(frozen=True)
class RegimeDefinition:
    key: str
    label: str
    description: str


def regime_definitions(cfg: ValidationConfig) -> list[RegimeDefinition]:
    vol = f"{cfg.high_vol_threshold:.0%}"
    return [
        RegimeDefinition(
            "high_vol", "High volatility", f"SPY {cfg.vol_window_days}-day realised volatility above {vol} (annualised)"
        ),
        RegimeDefinition(
            "low_vol", "Calm markets", f"SPY {cfg.vol_window_days}-day realised volatility at or below {vol}"
        ),
        RegimeDefinition(
            "rising_rates",
            "Rising yields",
            f"IEF (7-10y Treasuries) fell over the past {cfg.rates_window_days} trading days",
        ),
        RegimeDefinition(
            "falling_rates",
            "Falling yields",
            f"IEF rose or was flat over the past {cfg.rates_window_days} trading days",
        ),
        RegimeDefinition("recession", "Recession", "NBER-dated US recession"),
        RegimeDefinition("expansion", "Expansion", "Any period outside an NBER-dated recession"),
    ]


def classify_regimes(prices: pd.DataFrame, cfg: ValidationConfig) -> pd.DataFrame:
    """Boolean regime flags per date. Days with insufficient history are False."""
    idx = prices.index
    flags = pd.DataFrame(False, index=idx, columns=[d.key for d in regime_definitions(cfg)])

    spy_vol = prices["SPY"].pct_change(fill_method=None).rolling(cfg.vol_window_days).std() * np.sqrt(TRADING_DAYS)
    flags["high_vol"] = (spy_vol > cfg.high_vol_threshold).fillna(False)
    flags["low_vol"] = (spy_vol <= cfg.high_vol_threshold).fillna(False)

    ief_change = prices["IEF"].pct_change(cfg.rates_window_days, fill_method=None)
    flags["rising_rates"] = (ief_change < 0).fillna(False)
    flags["falling_rates"] = (ief_change >= 0).fillna(False)

    recession = pd.Series(False, index=idx)
    for start, end in cfg.recessions:
        recession |= (idx >= pd.Timestamp(start)) & (idx <= pd.Timestamp(end))
    flags["recession"] = recession
    flags["expansion"] = ~recession
    return flags


def regime_performance(
    returns: pd.Series,
    flags: pd.DataFrame,
    cfg: ValidationConfig,
    risk_free_rate: float,
) -> list[dict]:
    flags = flags.reindex(returns.index).fillna(False).astype(bool)
    rows = []
    for d in regime_definitions(cfg):
        r = returns[flags[d.key]]
        if r.empty:
            continue
        rows.append(
            {
                "key": d.key,
                "label": d.label,
                "description": d.description,
                "days": len(r),
                "share_of_days": len(r) / len(returns),
                "annualized_return": float(r.mean() * TRADING_DAYS),
                "volatility": float(r.std(ddof=1) * np.sqrt(TRADING_DAYS)) if len(r) > 1 else 0.0,
                "sharpe": sharpe_ratio(r, risk_free_rate),
            }
        )
    return rows
