"""Typed, validated access to the YAML configuration in ``research/config``."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

REBALANCE_FREQUENCIES = ("monthly", "quarterly", "annual")


class ConfigError(ValueError):
    """Raised when a configuration file is missing or invalid."""


@dataclass(frozen=True)
class Asset:
    ticker: str
    name: str
    asset_class: str
    sub_category: str
    role: str  # "risky" | "cash"


@dataclass(frozen=True)
class UniverseConfig:
    name: str
    data_start: str
    data_end: str | None
    price_field: str
    source: str
    assets: tuple[Asset, ...]

    @property
    def tickers(self) -> list[str]:
        return [a.ticker for a in self.assets]

    @property
    def risky_tickers(self) -> list[str]:
        return [a.ticker for a in self.assets if a.role == "risky"]

    @property
    def cash_tickers(self) -> list[str]:
        return [a.ticker for a in self.assets if a.role == "cash"]


@dataclass(frozen=True)
class BenchmarkConfig:
    key: str
    name: str
    description: str
    weights: dict[str, float]
    equal_weight_risky: bool
    rebalance: bool


@dataclass(frozen=True)
class BacktestConfig:
    evaluation_start: str
    initial_capital: float
    rebalance_frequency: str
    execution_lag_days: int
    commission_bps: float
    slippage_bps: float
    risk_free_rate: float
    cash_fallback: bool
    cash_preference: tuple[str, ...]
    cost_sensitivity_bps: tuple[float, ...]
    benchmarks: tuple[BenchmarkConfig, ...]

    @property
    def total_cost_bps(self) -> float:
        return self.commission_bps + self.slippage_bps


@dataclass(frozen=True)
class VerdictThresholds:
    survive_min_sharpe: float
    survive_min_cagr: float
    survive_max_drawdown: float
    survive_max_turnover: float
    survive_min_oos_sharpe: float
    reject_min_sharpe: float
    reject_max_turnover: float
    reject_min_oos_sharpe: float


@dataclass(frozen=True)
class ValidationConfig:
    train_end: str
    test_start: str
    vol_window_days: int
    high_vol_threshold: float
    rates_window_days: int
    recessions: tuple[tuple[str, str], ...]
    crises: dict[str, tuple[str, str]]
    robustness_strategies: tuple[str, ...]
    robustness_lookbacks: tuple[int, ...]
    robustness_frequencies: tuple[str, ...]
    verdict: VerdictThresholds
    max_abs_daily_return: float


@dataclass(frozen=True)
class LabConfig:
    universe: UniverseConfig
    backtest: BacktestConfig
    strategies: dict[str, dict[str, Any]]
    validation: ValidationConfig


# --------------------------------------------------------------------------- #
# Loading helpers
# --------------------------------------------------------------------------- #


def _read_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise ConfigError(f"Configuration file not found: {path}")
    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    if not isinstance(data, dict):
        raise ConfigError(f"Configuration file is empty or malformed: {path}")
    return data


def _require(mapping: dict[str, Any], key: str, where: str) -> Any:
    if key not in mapping or mapping[key] is None:
        raise ConfigError(f"Missing required key '{key}' in {where}")
    return mapping[key]


def _check_date(value: str, where: str) -> str:
    try:
        pd.Timestamp(value)
    except (ValueError, TypeError) as exc:
        raise ConfigError(f"Invalid date '{value}' in {where}") from exc
    return str(value)


def _parse_universe(raw: dict[str, Any]) -> UniverseConfig:
    u = _require(raw, "universe", "universe.yaml")
    assets_raw = _require(u, "assets", "universe.yaml")
    assets = []
    for ticker, spec in assets_raw.items():
        role = spec.get("role", "risky")
        if role not in ("risky", "cash"):
            raise ConfigError(f"Asset {ticker}: role must be 'risky' or 'cash', got '{role}'")
        assets.append(
            Asset(
                ticker=str(ticker).upper(),
                name=spec.get("name", ticker),
                asset_class=spec.get("asset_class", "Unknown"),
                sub_category=spec.get("sub_category", ""),
                role=role,
            )
        )
    if not any(a.role == "risky" for a in assets):
        raise ConfigError("universe.yaml must define at least one risky asset")
    return UniverseConfig(
        name=u.get("name", "Universe"),
        data_start=_check_date(_require(u, "data_start", "universe.yaml"), "universe.data_start"),
        data_end=_check_date(u["data_end"], "universe.data_end") if u.get("data_end") else None,
        price_field=u.get("price_field", "Close"),
        source=u.get("source", "Yahoo Finance"),
        assets=tuple(assets),
    )


def _parse_backtest(raw: dict[str, Any], universe: UniverseConfig) -> BacktestConfig:
    b = _require(raw, "backtest", "backtest.yaml")
    freq = b.get("rebalance_frequency", "monthly")
    if freq not in REBALANCE_FREQUENCIES:
        raise ConfigError(f"rebalance_frequency must be one of {REBALANCE_FREQUENCIES}, got '{freq}'")
    lag = int(b.get("execution_lag_days", 1))
    if lag < 1:
        raise ConfigError("execution_lag_days must be >= 1 to avoid look-ahead bias")
    for key in ("commission_bps", "slippage_bps"):
        if float(b.get(key, 0.0)) < 0:
            raise ConfigError(f"{key} must be non-negative")
    cash_pref = tuple(str(t).upper() for t in b.get("cash_preference", []))
    unknown = set(cash_pref) - set(universe.tickers)
    if unknown:
        raise ConfigError(f"cash_preference references unknown tickers: {sorted(unknown)}")

    benchmarks = []
    for key, spec in (raw.get("benchmarks") or {}).items():
        weights = {str(t).upper(): float(w) for t, w in (spec.get("weights") or {}).items()}
        equal_weight = bool(spec.get("equal_weight_risky", False))
        if not weights and not equal_weight:
            raise ConfigError(f"Benchmark {key} needs 'weights' or 'equal_weight_risky: true'")
        if weights and abs(sum(weights.values()) - 1.0) > 1e-9:
            raise ConfigError(f"Benchmark {key} weights must sum to 1.0")
        missing = set(weights) - set(universe.tickers)
        if missing:
            raise ConfigError(f"Benchmark {key} references unknown tickers: {sorted(missing)}")
        benchmarks.append(
            BenchmarkConfig(
                key=key,
                name=spec.get("name", key),
                description=spec.get("description", ""),
                weights=weights,
                equal_weight_risky=equal_weight,
                rebalance=bool(spec.get("rebalance", True)),
            )
        )

    return BacktestConfig(
        evaluation_start=_check_date(_require(b, "evaluation_start", "backtest.yaml"), "backtest.evaluation_start"),
        initial_capital=float(b.get("initial_capital", 100_000.0)),
        rebalance_frequency=freq,
        execution_lag_days=lag,
        commission_bps=float(b.get("commission_bps", 0.0)),
        slippage_bps=float(b.get("slippage_bps", 0.0)),
        risk_free_rate=float(b.get("risk_free_rate", 0.0)),
        cash_fallback=bool(b.get("cash_fallback", True)),
        cash_preference=cash_pref,
        cost_sensitivity_bps=tuple(float(x) for x in b.get("cost_sensitivity_bps", [])),
        benchmarks=tuple(benchmarks),
    )


def _parse_validation(raw: dict[str, Any]) -> ValidationConfig:
    v = _require(raw, "validation", "validation.yaml")
    reg = v.get("regimes", {})
    rob = v.get("robustness", {})
    verdict = _require(v, "verdict", "validation.yaml")
    survive = _require(verdict, "survive", "validation.verdict")
    reject = _require(verdict, "reject", "validation.verdict")
    dq = v.get("data_quality", {})

    freqs = tuple(rob.get("rebalance_frequencies", ["monthly"]))
    bad = [f for f in freqs if f not in REBALANCE_FREQUENCIES]
    if bad:
        raise ConfigError(f"Unsupported robustness rebalance frequencies: {bad}")

    train_end = _check_date(_require(v, "train_end", "validation.yaml"), "validation.train_end")
    test_start = _check_date(_require(v, "test_start", "validation.yaml"), "validation.test_start")
    if pd.Timestamp(test_start) <= pd.Timestamp(train_end):
        raise ConfigError("validation.test_start must be after validation.train_end")

    return ValidationConfig(
        train_end=train_end,
        test_start=test_start,
        vol_window_days=int(reg.get("vol_window_days", 21)),
        high_vol_threshold=float(reg.get("high_vol_threshold", 0.20)),
        rates_window_days=int(reg.get("rates_window_days", 21)),
        recessions=tuple((str(s), str(e)) for s, e in reg.get("recessions", [])),
        crises={str(k): (str(s), str(e)) for k, (s, e) in (v.get("crises") or {}).items()},
        robustness_strategies=tuple(rob.get("strategies", [])),
        robustness_lookbacks=tuple(int(x) for x in rob.get("lookback_days", [])),
        robustness_frequencies=freqs,
        verdict=VerdictThresholds(
            survive_min_sharpe=float(survive["min_sharpe"]),
            survive_min_cagr=float(survive["min_cagr"]),
            survive_max_drawdown=float(survive["max_drawdown"]),
            survive_max_turnover=float(survive["max_turnover"]),
            survive_min_oos_sharpe=float(survive["min_oos_sharpe"]),
            reject_min_sharpe=float(reject["min_sharpe"]),
            reject_max_turnover=float(reject["max_turnover"]),
            reject_min_oos_sharpe=float(reject["min_oos_sharpe"]),
        ),
        max_abs_daily_return=float(dq.get("max_abs_daily_return", 0.40)),
    )


def load_config(config_dir: Path) -> LabConfig:
    """Load and validate all configuration files from ``config_dir``."""
    config_dir = Path(config_dir)
    universe = _parse_universe(_read_yaml(config_dir / "universe.yaml"))
    backtest = _parse_backtest(_read_yaml(config_dir / "backtest.yaml"), universe)
    strategies = _require(_read_yaml(config_dir / "strategies.yaml"), "strategies", "strategies.yaml")
    validation = _parse_validation(_read_yaml(config_dir / "validation.yaml"))
    return LabConfig(universe=universe, backtest=backtest, strategies=dict(strategies), validation=validation)
