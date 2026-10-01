"""Human-readable outputs: a Markdown research report and CSV tables."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import pandas as pd

from ..backtest.metrics import PerformanceMetrics

if TYPE_CHECKING:
    from ..pipeline import LabResults


def _pct(x: float | None, digits: int = 1) -> str:
    return "n/a" if x is None else f"{x * 100:.{digits}f}%"


def _row(name: str, m: PerformanceMetrics) -> str:
    return (
        f"| {name} | {_pct(m.cagr)} | {_pct(m.volatility)} | {m.sharpe:.2f} | {m.sortino:.2f} | "
        f"{_pct(m.max_drawdown)} | {m.turnover:.1f}x | {_pct(m.cost_drag, 2)} |"
    )


def metrics_table(results: LabResults) -> pd.DataFrame:
    rows = {}
    for key, s in results.strategies.items():
        rows[key] = {"type": "strategy", "verdict": s.verdict.status, **s.metrics.to_dict()}
    for key, b in results.benchmarks.items():
        rows[key] = {"type": "benchmark", "verdict": "", **b.metrics.to_dict()}
    return pd.DataFrame(rows).T


def build_report(results: LabResults) -> str:
    cfg = results.config
    bt, v = cfg.backtest, cfg.validation
    idx = results.evaluation_index
    lines: list[str] = []
    add = lines.append

    add("# Systematic Alpha Lab - Research Report\n")
    add(
        f"*Generated from data through {idx[-1]:%Y-%m-%d}. Evaluation window "
        f"{idx[0]:%Y-%m-%d} to {idx[-1]:%Y-%m-%d} ({len(idx):,} trading days). "
        f"This file is produced by `alpha-lab run`; do not edit by hand.*\n"
    )

    add("## Setup\n")
    add(
        f"- **Universe:** {len(cfg.universe.tickers)} ETFs ({len(cfg.universe.risky_tickers)} risky, "
        f"{len(cfg.universe.cash_tickers)} cash-equivalent), {cfg.universe.source}."
    )
    lag = bt.execution_lag_days
    add(f"- **Rebalancing:** {bt.rebalance_frequency}; signal at close *t*, trade at close *t+{lag}*.")
    add(
        f"- **Costs:** {bt.commission_bps:g} bps commission + {bt.slippage_bps:g} bps slippage = "
        f"{bt.total_cost_bps:g} bps per unit of traded notional."
    )
    add(
        f"- **Cash:** unallocated weight is held in {' then '.join(bt.cash_preference)}."
        if bt.cash_fallback
        else "- **Cash:** unallocated weight earns 0%."
    )
    add(f"- **Sharpe/Sortino:** relative to a {bt.risk_free_rate:.0%} annual risk-free rate.")
    add(f"- **Out-of-sample:** {v.test_start} onward (rules were fixed; nothing is fitted).\n")

    add("## Verdicts\n")
    add("| Strategy | Verdict | Sharpe | CAGR | Max drawdown | Turnover | OOS Sharpe | Why |")
    add("| :-- | :-- | --: | --: | --: | --: | --: | :-- |")
    for s in results.strategies.values():
        m = s.metrics
        add(
            f"| {s.spec.name} | **{s.verdict.status}** | {m.sharpe:.2f} | {_pct(m.cagr)} | "
            f"{_pct(m.max_drawdown)} | {m.turnover:.1f}x | {s.split.out_of_sample.sharpe:.2f} | "
            f"{'; '.join(s.verdict.reasons)} |"
        )
    add("")

    add("## Performance after costs (strategies and benchmarks)\n")
    add("| Portfolio | CAGR | Volatility | Sharpe | Sortino | Max drawdown | Turnover | Cost drag / yr |")
    add("| :-- | --: | --: | --: | --: | --: | --: | --: |")
    for s in results.strategies.values():
        add(_row(s.spec.name, s.metrics))
    for b in results.benchmarks.values():
        add(_row(f"*{b.config.name}*", b.metrics))
    add("")

    add(f"## In-sample (to {v.train_end}) vs out-of-sample ({v.test_start} on)\n")
    add("| Strategy | IS Sharpe | OOS Sharpe | Sharpe retained | IS CAGR | OOS CAGR |")
    add("| :-- | --: | --: | --: | --: | --: |")
    for s in results.strategies.values():
        retained = s.split.sharpe_retained
        add(
            f"| {s.spec.name} | {s.split.in_sample.sharpe:.2f} | {s.split.out_of_sample.sharpe:.2f} | "
            f"{'n/a' if retained is None else f'{retained:.0%}'} | {_pct(s.split.in_sample.cagr)} | "
            f"{_pct(s.split.out_of_sample.cagr)} |"
        )
    add("")

    add("## Crisis windows (total return over the window)\n")
    names = [c["name"] for c in next(iter(results.strategies.values())).crises]
    add("| Strategy | " + " | ".join(names) + " |")
    add("| :-- |" + " --: |" * len(names))
    for s in results.strategies.values():
        add(f"| {s.spec.name} | " + " | ".join(_pct(c["total_return"]) for c in s.crises) + " |")
    add("")

    add("## Transaction-cost sensitivity (CAGR)\n")
    levels = [c["cost_bps"] for c in next(iter(results.strategies.values())).cost_sensitivity]
    add("| Strategy | " + " | ".join(f"{bps:g} bps" for bps in levels) + " |")
    add("| :-- |" + " --: |" * len(levels))
    for s in results.strategies.values():
        add(f"| {s.spec.name} | " + " | ".join(_pct(c["cagr"]) for c in s.cost_sensitivity) + " |")
    add("")

    if results.robustness:
        add("## Parameter sensitivity (Sharpe)\n")
        df = pd.DataFrame(results.robustness)
        for key, group in df.groupby("strategy", sort=False):
            pivot = group.pivot(index="lookback_days", columns="rebalance", values="sharpe")
            pivot = pivot[[f for f in v.robustness_frequencies if f in pivot.columns]]
            add(f"**{results.strategies[key].spec.name}** (rows: lookback in trading days)\n")
            add("| Lookback | " + " | ".join(pivot.columns) + " |")
            add("| --: |" + " --: |" * len(pivot.columns))
            for lookback, row in pivot.iterrows():
                add(f"| {lookback} | " + " | ".join(f"{x:.2f}" for x in row.to_numpy()) + " |")
            add("")

    if results.data_warnings:
        add("## Data warnings\n")
        for w in results.data_warnings:
            add(f"- {w}")
        add("")

    add("## Caveats\n")
    add("- Results are a historical simulation on 15 ETFs; they are not a forecast and not investment advice.")
    add("- Costs are a flat per-trade estimate; real spreads widen in stressed markets.")
    add("- Several ETFs launched in 2006-07, so the earliest months have a smaller universe.")
    add(
        "- Five strategies were tested against one dataset; with more trials, the chance that the best "
        "result is luck rises."
    )
    return "\n".join(lines) + "\n"


def write_research_outputs(results: LabResults, outputs_dir: Path) -> None:
    outputs_dir = Path(outputs_dir)
    daily_dir = outputs_dir / "daily"
    daily_dir.mkdir(parents=True, exist_ok=True)

    metrics_table(results).to_csv(outputs_dir / "summary_metrics.csv", index_label="portfolio")
    (outputs_dir / "research_report.md").write_text(build_report(results), encoding="utf-8")

    for key, item in {**results.strategies, **results.benchmarks}.items():
        item.backtest.to_frame().to_csv(daily_dir / f"{key}.csv", index_label="date")
