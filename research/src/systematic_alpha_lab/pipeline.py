"""End-to-end research pipeline.

``run_lab`` is pure computation (prices in, results out) so it can be tested
on synthetic data. ``run_pipeline`` adds the I/O around it: loading cached
data, verifying provenance, and writing reports and website data.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from .backtest import (
    BacktestResult,
    PerformanceMetrics,
    benchmark_schedule,
    calendar_year_returns,
    compute_metrics,
    run_backtest,
)
from .config import BenchmarkConfig, LabConfig, load_config
from .data import (
    DataError,
    align_prices,
    check_price_quality,
    load_universe,
    read_provenance,
    verify_provenance,
)
from .paths import ProjectPaths, get_paths
from .portfolio import apply_cash_fallback, build_schedule
from .signals import STRATEGIES, StrategySpec, compute_target_weights
from .validation import (
    SplitResult,
    Verdict,
    classify,
    classify_regimes,
    crisis_performance,
    regime_performance,
    train_test_split,
)

logger = logging.getLogger(__name__)


@dataclass
class StrategyResult:
    key: str
    spec: StrategySpec
    params: dict
    backtest: BacktestResult
    metrics: PerformanceMetrics
    annual_returns: pd.Series
    split: SplitResult
    regimes: list[dict]
    crises: list[dict]
    cost_sensitivity: list[dict]
    verdict: Verdict


@dataclass
class BenchmarkResult:
    key: str
    config: BenchmarkConfig
    backtest: BacktestResult
    metrics: PerformanceMetrics
    annual_returns: pd.Series


@dataclass
class LabResults:
    config: LabConfig
    prices: pd.DataFrame
    strategies: dict[str, StrategyResult]
    benchmarks: dict[str, BenchmarkResult]
    robustness: list[dict]
    data_warnings: list[str]

    @property
    def evaluation_index(self) -> pd.DatetimeIndex:
        return next(iter(self.strategies.values())).backtest.nav.index


# --------------------------------------------------------------------------- #
# Pure computation
# --------------------------------------------------------------------------- #


def _strategy_schedule(
    key: str,
    prices: pd.DataFrame,
    config: LabConfig,
    frequency: str,
    overrides: dict | None = None,
) -> pd.DataFrame:
    bt = config.backtest
    risky = prices[config.universe.risky_tickers]
    target = compute_target_weights(key, risky, config.strategies, overrides)
    if bt.cash_fallback:
        target = apply_cash_fallback(target, prices, bt.cash_preference)
    return build_schedule(target, frequency, pd.Timestamp(bt.evaluation_start), bt.execution_lag_days)


def _simulate(prices: pd.DataFrame, schedule: pd.DataFrame, config: LabConfig, cost_bps: float) -> BacktestResult:
    bt = config.backtest
    return run_backtest(
        prices,
        schedule,
        evaluation_start=bt.evaluation_start,
        cost_bps=cost_bps,
        lag=bt.execution_lag_days,
        initial_capital=bt.initial_capital,
    )


def _metrics(result: BacktestResult, config: LabConfig) -> PerformanceMetrics:
    return compute_metrics(result.returns, result.turnover, result.costs, config.backtest.risk_free_rate)


def run_robustness(prices: pd.DataFrame, config: LabConfig) -> list[dict]:
    """Re-run selected strategies across a lookback x rebalance-frequency grid."""
    v = config.validation
    rows = []
    for key in v.robustness_strategies:
        for lookback in v.robustness_lookbacks:
            for freq in v.robustness_frequencies:
                schedule = _strategy_schedule(key, prices, config, freq, {"lookback_days": lookback})
                m = _metrics(_simulate(prices, schedule, config, config.backtest.total_cost_bps), config)
                rows.append(
                    {
                        "strategy": key,
                        "lookback_days": lookback,
                        "rebalance": freq,
                        "sharpe": m.sharpe,
                        "cagr": m.cagr,
                        "max_drawdown": m.max_drawdown,
                        "turnover": m.turnover,
                        "is_baseline": lookback == config.strategies.get(key, {}).get("lookback_days")
                        and freq == config.backtest.rebalance_frequency,
                    }
                )
    return rows


def run_lab(prices: pd.DataFrame, config: LabConfig, *, include_robustness: bool = True) -> LabResults:
    bt, v = config.backtest, config.validation
    warmup_end = prices.index[0]
    if pd.Timestamp(bt.evaluation_start) <= warmup_end:
        raise ValueError("evaluation_start must leave room for signal warm-up history")

    data_warnings = check_price_quality(prices, v.max_abs_daily_return)
    for w in data_warnings:
        logger.warning("Data check: %s", w)

    regimes = classify_regimes(prices, v)
    oos_label = f"Sharpe since {pd.Timestamp(v.test_start).year} (out-of-sample)"

    strategies: dict[str, StrategyResult] = {}
    for key, spec in STRATEGIES.items():
        logger.info("Backtesting %s", spec.name)
        schedule = _strategy_schedule(key, prices, config, bt.rebalance_frequency)
        result = _simulate(prices, schedule, config, bt.total_cost_bps)
        metrics = _metrics(result, config)
        split = train_test_split(
            result.returns, result.turnover, result.costs, v.train_end, v.test_start, bt.risk_free_rate
        )
        sensitivity = []
        for bps in bt.cost_sensitivity_bps:
            m = _metrics(_simulate(prices, schedule, config, bps), config)
            sensitivity.append(
                {
                    "cost_bps": bps,
                    "cagr": m.cagr,
                    "sharpe": m.sharpe,
                    "final_value": bt.initial_capital * (1 + m.total_return),
                }
            )
        strategies[key] = StrategyResult(
            key=key,
            backtest=result,
            metrics=metrics,
            annual_returns=calendar_year_returns(result.returns),
            spec=spec,
            params=dict(config.strategies.get(key, {})),
            split=split,
            regimes=regime_performance(result.returns, regimes, v, bt.risk_free_rate),
            crises=crisis_performance(result.returns, v.crises),
            cost_sensitivity=sensitivity,
            verdict=classify(
                sharpe=metrics.sharpe,
                cagr=metrics.cagr,
                max_drawdown=metrics.max_drawdown,
                turnover=metrics.turnover,
                oos_sharpe=split.out_of_sample.sharpe,
                t=v.verdict,
                oos_label=oos_label,
            ),
        )

    benchmarks: dict[str, BenchmarkResult] = {}
    for bench in bt.benchmarks:
        logger.info("Backtesting benchmark %s", bench.name)
        schedule = benchmark_schedule(
            bench,
            prices,
            config.universe.risky_tickers,
            bt.rebalance_frequency,
            pd.Timestamp(bt.evaluation_start),
            bt.execution_lag_days,
        )
        result = _simulate(prices, schedule, config, bt.total_cost_bps)
        benchmarks[bench.key] = BenchmarkResult(
            key=bench.key,
            backtest=result,
            metrics=_metrics(result, config),
            annual_returns=calendar_year_returns(result.returns),
            config=bench,
        )

    robustness = run_robustness(prices, config) if include_robustness else []
    return LabResults(config, prices, strategies, benchmarks, robustness, data_warnings)


# --------------------------------------------------------------------------- #
# I/O wrapper
# --------------------------------------------------------------------------- #


def load_prices(config: LabConfig, paths: ProjectPaths, *, verify: bool = True) -> pd.DataFrame:
    u = config.universe
    if verify:
        record = read_provenance(paths.provenance_file)
        if record is None:
            raise DataError(f"Missing {paths.provenance_file}. Run `alpha-lab fetch` first.")
        verify_provenance(record, paths.raw_data_dir, u.tickers)
    frames = load_universe(u.tickers, paths.raw_data_dir, refresh=False, start=u.data_start, end=u.data_end)
    return align_prices(frames, u.data_start, u.data_end, u.price_field)


def run_pipeline(
    paths: ProjectPaths | None = None,
    *,
    verify_data: bool = True,
    write_web: bool = True,
    web_data_dir: Path | None = None,
) -> LabResults:
    from .reporting import write_research_outputs, write_site_data

    paths = paths or get_paths()
    config = load_config(paths.config_dir)
    prices = load_prices(config, paths, verify=verify_data)
    logger.info(
        "Loaded %d trading days x %d ETFs (%s to %s)",
        len(prices),
        prices.shape[1],
        prices.index[0].date(),
        prices.index[-1].date(),
    )

    results = run_lab(prices, config)
    provenance = read_provenance(paths.provenance_file)

    write_research_outputs(results, paths.outputs_dir)
    if write_web:
        target = web_data_dir or paths.web_data_dir
        write_site_data(results, target, provenance)
        logger.info("Website data written to %s", target)
    return results
