"""Builds ``lab-results.json``, the single data contract consumed by the website.

The TypeScript mirror of this schema lives in ``web/src/lib/types.ts``; bump
``SCHEMA_VERSION`` whenever the shape changes. Output is deterministic for a
given dataset (no wall-clock timestamps) so regenerating it only produces a
diff when results actually change.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pandas as pd

from ..backtest.metrics import PerformanceMetrics, drawdown_series
from ..data import inception_dates
from ..signals import slug

if TYPE_CHECKING:
    from ..pipeline import LabResults

SCHEMA_VERSION = 2
OUTPUT_FILE = "lab-results.json"


def _num(x: float | None, digits: int = 6) -> float | None:
    if x is None:
        return None
    x = float(x)
    if not math.isfinite(x):
        return None
    return round(x, digits)


def _metrics(m: PerformanceMetrics) -> dict[str, Any]:
    return {
        "start": m.start,
        "end": m.end,
        "years": _num(m.years, 2),
        "total_return": _num(m.total_return),
        "cagr": _num(m.cagr),
        "volatility": _num(m.volatility),
        "sharpe": _num(m.sharpe, 4),
        "sortino": _num(m.sortino, 4),
        "max_drawdown": _num(m.max_drawdown),
        "calmar": _num(m.calmar, 4),
        "turnover": _num(m.turnover, 4),
        "cost_drag": _num(m.cost_drag),
    }


def _weekly_positions(index: pd.DatetimeIndex) -> list[int]:
    """Positions of the last trading day of each week (always incl. the final day)."""
    last_per_week = pd.Series(range(len(index)), index=index).groupby(index.to_period("W-FRI")).max()
    positions = sorted(int(p) for p in last_per_week.to_numpy())
    if positions[0] != 0:
        positions.insert(0, 0)
    return positions


def _annual(series: pd.Series) -> dict[str, float | None]:
    return {str(int(year)): _num(value) for year, value in series.items()}


def build_site_data(results: LabResults, provenance: dict | None) -> dict[str, Any]:
    cfg = results.config
    bt, v, u = cfg.backtest, cfg.validation, cfg.universe
    eval_index = results.evaluation_index
    positions = _weekly_positions(eval_index)
    sampled_dates = [eval_index[p].strftime("%Y-%m-%d") for p in positions]
    inceptions = inception_dates(results.prices)

    def series_block(backtest) -> dict[str, list]:
        nav = backtest.nav.to_numpy()
        dd = drawdown_series(backtest.returns).to_numpy()
        return {
            "nav": [_num(nav[p], 2) for p in positions],
            "drawdown": [_num(dd[p], 5) for p in positions],
        }

    strategies = []
    for key, s in results.strategies.items():
        last_weights = s.backtest.weights.iloc[-1].sort_values(ascending=False)
        allocation = [{"ticker": t, "weight": _num(w, 4)} for t, w in last_weights.items() if w > 1e-4]
        strategies.append(
            {
                "key": key,
                "slug": slug(key),
                "name": s.spec.name,
                "family": s.spec.family,
                "summary": s.spec.summary,
                "rule": s.spec.rule,
                "hypothesis": s.spec.hypothesis,
                "params": s.params,
                "verdict": {
                    "status": s.verdict.status,
                    "reasons": s.verdict.reasons,
                    "checks": [
                        {**c.to_dict(), "value": _num(c.value, 4), "threshold": _num(c.threshold, 4)}
                        for c in s.verdict.checks
                    ],
                },
                "metrics": _metrics(s.metrics),
                "split": {
                    "in_sample": _metrics(s.split.in_sample),
                    "out_of_sample": _metrics(s.split.out_of_sample),
                    "sharpe_retained": _num(s.split.sharpe_retained, 4),
                },
                "annual_returns": _annual(s.annual_returns),
                "regimes": [
                    {**r, **{k: _num(r[k], 6) for k in ("share_of_days", "annualized_return", "volatility", "sharpe")}}
                    for r in s.regimes
                ],
                "crises": [
                    {**c, "total_return": _num(c["total_return"]), "max_drawdown": _num(c["max_drawdown"])}
                    for c in s.crises
                ],
                "cost_sensitivity": [
                    {
                        "cost_bps": _num(c["cost_bps"], 2),
                        "cagr": _num(c["cagr"]),
                        "sharpe": _num(c["sharpe"], 4),
                        "final_value": _num(c["final_value"], 2),
                    }
                    for c in s.cost_sensitivity
                ],
                "allocation": {"as_of": eval_index[-1].strftime("%Y-%m-%d"), "weights": allocation},
                "series": series_block(s.backtest),
            }
        )

    benchmarks = [
        {
            "key": key,
            "name": b.config.name,
            "description": b.config.description,
            "metrics": _metrics(b.metrics),
            "annual_returns": _annual(b.annual_returns),
            "series": series_block(b.backtest),
        }
        for key, b in results.benchmarks.items()
    ]

    t = v.verdict
    payload = {
        "schema_version": SCHEMA_VERSION,
        "meta": {
            "universe_name": u.name,
            "source": u.source,
            "data_start": results.prices.index[0].strftime("%Y-%m-%d"),
            "data_end": results.prices.index[-1].strftime("%Y-%m-%d"),
            "evaluation_start": eval_index[0].strftime("%Y-%m-%d"),
            "evaluation_end": eval_index[-1].strftime("%Y-%m-%d"),
            "trading_days": len(eval_index),
            "initial_capital": bt.initial_capital,
            "rebalance_frequency": bt.rebalance_frequency,
            "execution_lag_days": bt.execution_lag_days,
            "commission_bps": bt.commission_bps,
            "slippage_bps": bt.slippage_bps,
            "total_cost_bps": bt.total_cost_bps,
            "risk_free_rate": bt.risk_free_rate,
            "cash_fallback": bt.cash_fallback,
            "cash_preference": list(bt.cash_preference),
            "train_end": v.train_end,
            "test_start": v.test_start,
            "data_retrieved_at": (provenance or {}).get("retrieved_at_utc"),
        },
        "verdict_rules": {
            "survive": {
                "min_sharpe": t.survive_min_sharpe,
                "min_cagr": t.survive_min_cagr,
                "max_drawdown": t.survive_max_drawdown,
                "max_turnover": t.survive_max_turnover,
                "min_oos_sharpe": t.survive_min_oos_sharpe,
            },
            "reject": {
                "min_sharpe": t.reject_min_sharpe,
                "max_turnover": t.reject_max_turnover,
                "min_oos_sharpe": t.reject_min_oos_sharpe,
            },
        },
        "universe": [
            {
                "ticker": a.ticker,
                "name": a.name,
                "asset_class": a.asset_class,
                "sub_category": a.sub_category,
                "role": a.role,
                "inception": inceptions[a.ticker].strftime("%Y-%m-%d"),
                "sha256": ((provenance or {}).get("tickers", {}).get(a.ticker) or {}).get("sha256"),
            }
            for a in u.assets
        ],
        "strategies": strategies,
        "benchmarks": benchmarks,
        "robustness": [
            {**r, **{k: _num(r[k], 6) for k in ("sharpe", "cagr", "max_drawdown", "turnover")}}
            for r in results.robustness
        ],
        "dates": sampled_dates,
        "data_warnings": results.data_warnings,
    }
    return payload


def write_site_data(results: LabResults, target_dir: Path, provenance: dict | None) -> Path:
    target_dir = Path(target_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    path = target_dir / OUTPUT_FILE
    payload = build_site_data(results, provenance)
    path.write_text(json.dumps(payload, separators=(",", ":"), allow_nan=False) + "\n", encoding="utf-8")
    return path
