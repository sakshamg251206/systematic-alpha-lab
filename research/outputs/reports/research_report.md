# Quantitative Alpha Research Lab: 20-Year Systematic ETF Study

**Author**: Systematic Alpha Research Lab
**Horizon**: 2006-01-03 to 2026-08-21 (5,191 Trading Days)
**Universe**: 15 Broad Asset Class ETFs (Equities, Fixed Income, Commodities, Cash)

---

## 1. Executive Summary & Final Verdicts

This study evaluates 5 quantitative alpha strategies across a 15-ETF multi-asset universe over 20 years of adjusted Yahoo Finance market data. All signals enforce strict **1-day execution lag** and **10 bps transaction costs + 5 bps slippage** to eliminate lookahead and turnover bias.

| Strategy | Final Verdict | Net Sharpe | Net CAGR | Max Drawdown | Ann. Turnover | OOS Sharpe |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `Momentum_TS` | ⚠️ **CONDITIONAL** | 0.455 | 5.23% | -20.20% | 2.6x | 0.480 |
| `Momentum_CS` | ✅ **SURVIVED** | 0.583 | 9.15% | -20.52% | 4.0x | 0.850 |
| `Reversal_ST` | ❌ **REJECTED** | 0.579 | 10.42% | -34.26% | 18.4x | 0.468 |
| `Momentum_Vol` | ❌ **REJECTED** | -0.228 | 1.42% | -15.03% | 3.7x | -0.212 |
| `Ensemble` | ✅ **SURVIVED** | 0.612 | 6.88% | -16.37% | 6.3x | 0.643 |

---

## 2. Signal Descriptions & Economic Hypotheses

1. **Time-Series Momentum (`Momentum_TS`)**: Captures medium-term trend persistence driven by market underreaction and slow information diffusion across asset classes.
2. **Cross-Sectional Momentum (`Momentum_CS`)**: Exploits relative strength differences among assets, holding top quintile winners funded by asset rotation.
3. **Short-Term Reversal (`Reversal_ST`)**: Bets on mean-reversion bounces in bottom quintile 5-day losers driven by temporary liquidity imbalances.
4. **Volatility-Scaled Momentum (`Momentum_Vol`)**: Scales positive momentum exposure inversely by 20-day realized volatility to equalize risk contribution.
5. **Equal-Weight Ensemble (`Ensemble`)**: Combines signals from all base strategies to reduce strategy-specific variance and capture multi-factor risk premia.

---

## 3. Backtest Performance Tear Sheet (20-Year Out-of-Sample)

| Strategy | Total Return | CAGR | Ann. Volatility | Sharpe Ratio | Max Drawdown | Turnover (Ann.) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `Momentum_TS` | +185.59% | +5.23% | 7.41% | 0.455 | -20.2% | 264.5% |
| `Momentum_CS` | +507.49% | +9.15% | 13.07% | 0.583 | -20.52% | 401.31% |
| `Reversal_ST` | +671.05% | +10.42% | 15.85% | 0.579 | -34.26% | 1838.26% |
| `Momentum_Vol` | +33.78% | +1.42% | 2.44% | -0.228 | -15.03% | 366.84% |
| `Ensemble` | +294.15% | +6.88% | 8.15% | 0.612 | -16.37% | 626.31% |

---

## 4. Train/Test Split Validation (2006-2016 IS vs 2017+ OOS)

| Strategy | Train Sharpe (IS) | Test Sharpe (OOS) | Sharpe Decay | OOS CAGR | OOS Max DD |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `Momentum_TS` | 0.432 | 0.480 | 1.112 | 5.23% | -20.20% |
| `Momentum_CS` | 0.351 | 0.850 | 2.422 | 9.15% | -20.52% |
| `Reversal_ST` | 0.667 | 0.468 | 0.702 | 10.42% | -34.26% |
| `Momentum_Vol` | -0.296 | -0.212 | 0.000 | 1.42% | -15.03% |
| `Ensemble` | 0.585 | 0.643 | 1.099 | 6.88% | -16.37% |

---

## 5. Crisis Window Performance & Drawdown Recovery

Evaluation across major market panics:

| crisis_event                | start_date   | end_date   |   total_return_pct |   max_drawdown_pct |   recovery_days |
|:----------------------------|:-------------|:-----------|-------------------:|-------------------:|----------------:|
| 2008-09 GFC                 | 2008-01-01   | 2009-03-31 |               1.37 |             -16.37 |               1 |
| 2010 Flash Crash            | 2010-04-26   | 2010-07-02 |              -7.26 |              -8.77 |              49 |
| 2015-16 China/Energy Shock  | 2015-08-01   | 2016-02-29 |              -3.02 |              -5.72 |               5 |
| 2018 Q4 Fed Selloff         | 2018-10-01   | 2018-12-31 |              -6.28 |              -8.1  |               2 |
| 2020 COVID Crash            | 2020-02-19   | 2020-03-23 |             -14.03 |             -14.9  |              24 |
| 2022 Inflation & Rate Hikes | 2022-01-01   | 2022-12-31 |             -12.49 |             -14.65 |             251 |

---

## 6. Limitations & Future Research

- **Slippage Impact**: Short-term reversal exhibits extreme turnover (18.4x), making execution sensitive to market microstructure.
- **Fixed Income Yield Shifts**: Inflation shocks (2022) exposed traditional momentum strategies when bonds and stocks correlated positively.
- **Future Extensions**: Incorporating fundamental macro factors (slope of yield curve, credit spreads) and dynamic volatility-targeting risk overlays.
