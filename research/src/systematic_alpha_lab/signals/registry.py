"""Strategy metadata and a single entry point to compute target weights."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

import pandas as pd

from . import strategies


@dataclass(frozen=True)
class StrategySpec:
    key: str
    name: str
    family: str
    summary: str  # plain-language, one sentence
    rule: str  # precise trading rule
    hypothesis: str  # why it might work
    fn: Callable[..., pd.DataFrame] | None


STRATEGIES: dict[str, StrategySpec] = {
    spec.key: spec
    for spec in [
        StrategySpec(
            key="Momentum_TS",
            name="Time-Series Momentum",
            family="Trend following",
            summary="Own whatever has gone up over the past year; step aside into cash when it hasn't.",
            rule="Each month, equal-weight every ETF whose trailing 12-month return is positive. "
            "If none qualify, hold cash.",
            hypothesis="Investors under-react to new information and institutional flows chase "
            "performance, so medium-term trends tend to persist. Going to cash in downtrends "
            "should cut the worst drawdowns.",
            fn=strategies.momentum_ts,
        ),
        StrategySpec(
            key="Momentum_CS",
            name="Cross-Sectional Momentum",
            family="Relative strength",
            summary="Each month, hold the few ETFs that have outperformed the rest over the past year.",
            rule="Each month, rank ETFs by trailing 12-month return and equal-weight the top 20% "
            "(3 of 13 risky ETFs). Always fully invested.",
            hypothesis="Capital rotates slowly between asset classes, so recent relative winners "
            "tend to keep outperforming relative losers.",
            fn=strategies.momentum_cs,
        ),
        StrategySpec(
            key="Reversal_ST",
            name="Short-Term Reversal",
            family="Mean reversion",
            summary="Buy last week's biggest losers and hope for a bounce.",
            rule="Each month, rank ETFs by trailing 5-day return and equal-weight the bottom 20%.",
            hypothesis="Sharp short-term sell-offs are often driven by forced selling and temporary "
            "liquidity demand, which tends to partially reverse.",
            fn=strategies.reversal_st,
        ),
        StrategySpec(
            key="Momentum_Vol",
            name="Volatility-Scaled Momentum",
            family="Risk-balanced trend",
            summary="Like time-series momentum, but put less money into the jumpiest assets.",
            rule="Each month, hold ETFs with a positive 12-month return, weighted by 1 / (20-day "
            "realised volatility) so each position carries similar risk. If none qualify, hold cash.",
            hypothesis="Equal-dollar trend portfolios are dominated by their most volatile holdings. "
            "Balancing risk should give a smoother return stream for a similar trend premium.",
            fn=strategies.momentum_vol,
        ),
        StrategySpec(
            key="Ensemble",
            name="Equal-Weight Ensemble",
            family="Diversified blend",
            summary="Split the money equally across the four strategies above.",
            rule="Average the target weights of the four strategies above; any unallocated remainder is held in cash.",
            hypothesis="Signals that fail at different times diversify each other, so the blend "
            "should be more stable than any single component.",
            fn=None,
        ),
    ]
}


def slug(key: str) -> str:
    return key.lower()


def compute_target_weights(
    key: str,
    risky_prices: pd.DataFrame,
    params: Mapping[str, Mapping[str, Any]],
    overrides: Mapping[str, Any] | None = None,
) -> pd.DataFrame:
    """Unlagged target weights for ``key`` using its configured parameters."""
    if key not in STRATEGIES:
        raise KeyError(f"Unknown strategy '{key}'. Known: {sorted(STRATEGIES)}")
    spec = STRATEGIES[key]
    own = dict(params.get(key, {}))
    own.update(overrides or {})

    if key == "Ensemble":
        components = own.get("components") or [k for k in STRATEGIES if k != "Ensemble"]
        if "Ensemble" in components:
            raise ValueError("Ensemble cannot contain itself")
        return strategies.ensemble([compute_target_weights(c, risky_prices, params) for c in components])

    assert spec.fn is not None
    return spec.fn(risky_prices, **own)
