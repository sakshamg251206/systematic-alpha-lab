# Systematic Alpha Lab - Research Report

*Generated from data through 2026-08-21. Evaluation window 2007-02-01 to 2026-08-21 (4,920 trading days). This file is produced by `alpha-lab run`; do not edit by hand.*

## Setup

- **Universe:** 15 ETFs (13 risky, 2 cash-equivalent), Yahoo Finance (yfinance, auto_adjust=True).
- **Rebalancing:** monthly; signal at close *t*, trade at close *t+1*.
- **Costs:** 10 bps commission + 5 bps slippage = 15 bps per unit of traded notional.
- **Cash:** unallocated weight is held in BIL then SHV.
- **Sharpe/Sortino:** relative to a 2% annual risk-free rate.
- **Out-of-sample:** 2017-01-01 onward (rules were fixed; nothing is fitted).

## Verdicts

| Strategy | Verdict | Sharpe | CAGR | Max drawdown | Turnover | OOS Sharpe | Why |
| :-- | :-- | --: | --: | --: | --: | --: | :-- |
| Time-Series Momentum | **REJECTED** | 0.39 | 5.3% | -28.7% | 3.3x | 0.32 | Sharpe ratio 0.39 is below the 0.40 rejection floor |
| Cross-Sectional Momentum | **CONDITIONAL** | 0.42 | 7.2% | -28.3% | 5.4x | 0.64 | Sharpe ratio after costs: 0.42 (needs >= 0.50); Worst loss from peak: 28.3% (needs < 25.0%) |
| Short-Term Reversal | **REJECTED** | 0.56 | 10.3% | -41.4% | 17.6x | 0.43 | Turnover of 17.6x per year exceeds the 10x limit |
| Volatility-Scaled Momentum | **REJECTED** | 0.04 | 2.0% | -28.6% | 4.0x | -0.10 | Sharpe ratio 0.04 is below the 0.40 rejection floor; Out-of-sample Sharpe -0.10 is below the 0.20 rejection floor |
| Equal-Weight Ensemble | **SURVIVED** | 0.51 | 6.6% | -22.0% | 6.3x | 0.47 | Passes all five survival tests |

## Performance after costs (strategies and benchmarks)

| Portfolio | CAGR | Volatility | Sharpe | Sortino | Max drawdown | Turnover | Cost drag / yr |
| :-- | --: | --: | --: | --: | --: | --: | --: |
| Time-Series Momentum | 5.3% | 9.4% | 0.39 | 0.53 | -28.7% | 3.3x | 0.50% |
| Cross-Sectional Momentum | 7.2% | 14.5% | 0.42 | 0.57 | -28.3% | 5.4x | 0.82% |
| Short-Term Reversal | 10.3% | 16.3% | 0.56 | 0.79 | -41.4% | 17.6x | 2.64% |
| Volatility-Scaled Momentum | 2.0% | 5.9% | 0.04 | 0.05 | -28.6% | 4.0x | 0.61% |
| Equal-Weight Ensemble | 6.6% | 9.6% | 0.51 | 0.70 | -22.0% | 6.3x | 0.94% |
| *S&P 500 (SPY)* | 10.9% | 19.6% | 0.53 | 0.74 | -55.2% | 0.1x | 0.01% |
| *60/40 Stocks/Bonds* | 8.2% | 11.0% | 0.60 | 0.84 | -32.2% | 0.3x | 0.04% |
| *Equal-Weight Universe* | 6.8% | 9.7% | 0.52 | 0.73 | -30.1% | 0.4x | 0.06% |

## In-sample (to 2016-12-31) vs out-of-sample (2017-01-01 on)

| Strategy | IS Sharpe | OOS Sharpe | Sharpe retained | IS CAGR | OOS CAGR |
| :-- | --: | --: | --: | --: | --: |
| Time-Series Momentum | 0.49 | 0.32 | 65% | 5.8% | 4.9% |
| Cross-Sectional Momentum | 0.21 | 0.64 | 300% | 4.1% | 10.6% |
| Short-Term Reversal | 0.68 | 0.43 | 63% | 12.8% | 7.7% |
| Volatility-Scaled Momentum | 0.34 | -0.10 | -29% | 3.1% | 0.9% |
| Equal-Weight Ensemble | 0.56 | 0.47 | 84% | 6.9% | 6.4% |

## Crisis windows (total return over the window)

| Strategy | 2008 Global Financial Crisis | 2010 Flash Crash & Euro Crisis | 2015-16 China & Oil Shock | 2018 Q4 Fed Selloff | 2020 COVID Crash | 2022 Inflation & Rate Hikes |
| :-- | --: | --: | --: | --: | --: | --: |
| Time-Series Momentum | 0.4% | -6.2% | -4.3% | -12.9% | -12.4% | -19.2% |
| Cross-Sectional Momentum | -6.9% | -16.4% | -11.9% | -15.1% | -8.5% | -10.2% |
| Short-Term Reversal | -15.3% | -9.5% | -5.0% | -9.4% | -32.7% | -12.1% |
| Volatility-Scaled Momentum | 1.0% | -1.6% | -0.5% | -4.4% | -4.7% | -19.2% |
| Equal-Weight Ensemble | -4.7% | -8.5% | -5.3% | -10.4% | -14.8% | -14.8% |

## Transaction-cost sensitivity (CAGR)

| Strategy | 0 bps | 5 bps | 15 bps | 25 bps | 50 bps |
| :-- | --: | --: | --: | --: | --: |
| Time-Series Momentum | 5.9% | 5.7% | 5.3% | 5.0% | 4.1% |
| Cross-Sectional Momentum | 8.1% | 7.8% | 7.2% | 6.7% | 5.2% |
| Short-Term Reversal | 13.2% | 12.2% | 10.3% | 8.4% | 3.7% |
| Volatility-Scaled Momentum | 2.7% | 2.4% | 2.0% | 1.6% | 0.6% |
| Equal-Weight Ensemble | 7.6% | 7.3% | 6.6% | 6.0% | 4.3% |

## Parameter sensitivity (Sharpe)

**Time-Series Momentum** (rows: lookback in trading days)

| Lookback | monthly | quarterly | annual |
| --: | --: | --: | --: |
| 126 | 0.44 | 0.41 | 0.45 |
| 252 | 0.39 | 0.34 | 0.30 |
| 378 | 0.42 | 0.39 | 0.35 |

**Cross-Sectional Momentum** (rows: lookback in trading days)

| Lookback | monthly | quarterly | annual |
| --: | --: | --: | --: |
| 126 | 0.59 | 0.40 | 0.35 |
| 252 | 0.42 | 0.25 | 0.38 |
| 378 | 0.52 | 0.40 | 0.38 |

## Caveats

- Results are a historical simulation on 15 ETFs; they are not a forecast and not investment advice.
- Costs are a flat per-trade estimate; real spreads widen in stressed markets.
- Several ETFs launched in 2006-07, so the earliest months have a smaller universe.
- Five strategies were tested against one dataset; with more trials, the chance that the best result is luck rises.
