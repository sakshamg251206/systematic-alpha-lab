# Validation Protocol & Robustness Testing

## 1. Train/Test Out-of-Sample Split
- **In-Sample (Train)**: `2006-01-03` to `2016-12-31` (11 years)
- **Out-of-Sample (Test)**: `2017-01-01` to `2026-08-21` (9+ years)
- **Metric Decay Ratio**:
  $$\text{Decay} = \frac{\text{Sharpe}_{\text{OOS}}}{\text{Sharpe}_{\text{IS}}}$$

---

## 2. Walk-Forward Analysis
- Expanding window starting at 5 years (2006-2010), expanding annually through 2026.
- Tests multi-year performance stability across expanding horizons.

---

## 3. Parameter Sensitivity Grid
- **Momentum Lookbacks**: 6 months (126 days), 12 months (252 days), 18 months (378 days).
- **Rebalance Frequency**: Monthly, Quarterly, Annual.

---

## 4. Market Regime Breakdown (6 Regimes)
1. **High Volatility**: SPY 21-day annualized vol $> 20\%$.
2. **Low Volatility**: SPY 21-day annualized vol $\le 20\%$.
3. **Rising Rates**: IEF 21-day price return $< 0\%$ (Treasury yields rising).
4. **Falling Rates**: IEF 21-day price return $\ge 0\%$.
5. **Recession**: NBER historical recession windows (2007-12 to 2009-06, 2020-02 to 2020-04).
6. **Expansion**: Non-recession growth periods.

---

## 5. Historical Crisis Windows
- **2008-09 GFC**: Global Financial Crisis crash.
- **2010 Flash Crash**: Intra-day market crash & liquidity freeze.
- **2015-16 Energy/China Shock**: Commodities collapse & yuan devaluation.
- **2018 Q4 Fed Selloff**: Quantitative tightening market decline.
- **2020 COVID Crash**: Rapid market crash & volatility surge.
- **2022 Rate Hikes**: Rapid inflation shock & bond-equity co-crash.
