# Methodology

This document specifies exactly how the lab produces its results. Every number
below comes from the YAML files in [`research/config/`](../research/config); if
the two ever disagree, the configuration is authoritative.

- [1. Research question](#1-research-question)
- [2. Data](#2-data)
- [3. Strategies](#3-strategies)
- [4. Portfolio simulation](#4-portfolio-simulation)
- [5. Metrics](#5-metrics)
- [6. Validation](#6-validation)
- [7. Verdict rules](#7-verdict-rules)
- [8. Known limitations](#8-known-limitations)

## 1. Research question

Can simple, rule-based trading signals deliver robust returns on a liquid
multi-asset ETF universe **after** execution delay, transaction costs and a
change of market regime? Each strategy is a fixed rule; nothing is fitted to
the data, and every strategy is judged by the same pre-declared thresholds.

## 2. Data

| Item | Setting |
| :-- | :-- |
| Source | Yahoo Finance via `yfinance`, `auto_adjust=True` (dividend- and split-adjusted) |
| Field | Daily adjusted close |
| History downloaded | 2006-01-03 onward |
| Evaluation window | 2007-02-01 onward (the year before is signal warm-up) |
| Cache | `research/data/raw/<TICKER>.csv`, committed to the repository |
| Integrity | SHA-256 of every file in `research/data/metadata/provenance.json`, verified on every run |

**Universe.** 15 ETFs: 13 *tradable* (US/international equities, Treasuries,
TIPS, credit, commodities, gold) and 2 *cash* funds (BIL, SHV). Cash funds are
never chosen by a signal; they only hold weight a strategy leaves unallocated.

**Calendar alignment.** Prices are aligned on the union of trading dates.
Before a fund's first price the value stays `NaN` and the fund cannot be held
(no back-filling). After inception, an isolated missing day is forward-filled,
which implies a zero return for that day.

**Quality checks** (before every backtest): sorted unique dates and strictly
positive prices are enforced; daily moves larger than 40% are reported as
warnings.

## 3. Strategies

All strategies are long-only and unlevered. Each produces *target weights*
from prices up to and including the signal date.

| Key | Rule | Parameters |
| :-- | :-- | :-- |
| `Momentum_TS` | Equal-weight every tradable ETF with a positive trailing return; cash if none | 252-day lookback |
| `Momentum_CS` | Equal-weight the top 20% of tradable ETFs ranked by trailing return (`ceil(0.2 × n)`, at least one) | 252-day lookback |
| `Reversal_ST` | Equal-weight the bottom 20% ranked by trailing return | 5-day lookback |
| `Momentum_Vol` | Hold ETFs with positive trailing return, weighted ∝ 1 / 20-day realised volatility; cash if none | 252 / 20 days |
| `Ensemble` | Average of the four target-weight vectors above; remainder to cash | — |

Rationale for each rule is shown on the website and in
[`signals/registry.py`](../research/src/systematic_alpha_lab/signals/registry.py).

## 4. Portfolio simulation

The engine ([`backtest/engine.py`](../research/src/systematic_alpha_lab/backtest/engine.py))
simulates the portfolio day by day.

```mermaid
sequenceDiagram
    participant S as Signal
    participant E as Engine
    participant P as Portfolio
    Note over S: Close of last trading day of month (t)
    S->>E: Target weights from prices ≤ t
    Note over E: Close of t + 1 (execution lag)
    E->>P: Trade from drifted weights to target, pay cost
    Note over P: t + 2 onward
    P->>P: Holdings earn returns and drift with prices
```

- **Rebalancing:** monthly, at the last trading day of each completed month.
- **Execution lag:** 1 trading day. The trade fills at that day's close, so a
  signal can never benefit from the price move that produced it.
- **Costs:** 10 bps commission + 5 bps slippage = **15 bps** per unit of traded
  notional: `cost = Σ |w_target − w_drifted| × 0.0015`.
- **Drift:** between rebalances weights move with prices
  (`w ← w·(1+r) / (1 + w·r)`); no free daily rebalancing.
- **Cash:** unallocated weight is held in BIL, or SHV before BIL existed.
- **Start:** every portfolio starts in cash on 2007-02-01 and buys at that
  close, so strategies and benchmarks share an identical evaluation window.

**Benchmarks** (same engine, same costs): SPY bought once and held; 60% SPY /
40% IEF rebalanced monthly; equal weight across all tradable ETFs rebalanced
monthly.

## 5. Metrics

All metrics use daily **net** returns.

| Metric | Definition |
| :-- | :-- |
| CAGR | `(Π(1+r))^(1/years) − 1`, years measured in calendar days / 365.25 |
| Volatility | `std(r) × √252` |
| Sharpe | `mean(r − r_f) / std(r) × √252`, with `r_f` the daily equivalent of 2% a year |
| Sortino | as Sharpe, using downside deviation of excess returns |
| Max drawdown | largest fall of the wealth index below its running peak; the starting capital counts as a peak |
| Turnover | `Σ |Δw| / years` (2× = trading twice the portfolio value per year) |
| Cost drag | annual return lost to costs |

## 6. Validation

| Test | What it does |
| :-- | :-- |
| Out-of-sample split | Metrics reported separately for 2007-02 → 2016-12 and 2017-01 → end. Nothing is fitted, so this measures decay after the rule was "designed". |
| Crisis windows | Return, worst drawdown and trading days from trough to the pre-crisis high, for six episodes (2008 GFC to 2022 rate hikes). `null` = not recovered by the end of the data. |
| Market regimes | Returns grouped by SPY 21-day realised volatility (above/below 20%), IEF 21-day return (rising/falling yields) and NBER recession dates. Descriptive only. |
| Cost sensitivity | Each strategy re-simulated at 0, 5, 15, 25 and 50 bps. |
| Parameter grid | Both momentum strategies at 6/12/18-month lookbacks × monthly/quarterly/annual rebalancing. |

## 7. Verdict rules

Checked in this order by [`validation/verdict.py`](../research/src/systematic_alpha_lab/validation/verdict.py):

```mermaid
flowchart TD
    A[Strategy metrics after costs] --> B{"Any hard failure?<br/>Sharpe &lt; 0.40<br/>Turnover &gt; 10×<br/>OOS Sharpe &lt; 0.20"}
    B -- yes --> R[REJECTED]
    B -- no --> C{"All five survival tests?<br/>Sharpe ≥ 0.50 · CAGR &gt; 2%<br/>Max DD &lt; 25% · Turnover &lt; 8×<br/>OOS Sharpe ≥ 0.30"}
    C -- yes --> S[SURVIVED]
    C -- no --> D[CONDITIONAL<br/>lists the failed tests]
```

## 8. Known limitations

- **One historical path.** A different period, universe or cost level can
  change verdicts; the parameter grid shows how fragile momentum Sharpe
  ratios are to the lookback choice.
- **Absolute thresholds.** The verdict does not require beating a benchmark.
  In the current results the only survivor (Ensemble, Sharpe 0.51) has a lower
  Sharpe ratio and return than a passive 60/40 portfolio (0.60).
- **Flat costs.** Real spreads widen in stress, which would hurt the
  high-turnover reversal strategy most.
- **Multiple testing.** Five strategies on one dataset; no deflated-Sharpe or
  similar correction is applied.
- **Fixed risk-free rate.** Sharpe ratios use a constant 2%, while actual
  T-bill yields ranged from about 0% to 5% over the period.
- **Taxes** are ignored; ETF expense ratios are already reflected in prices.
