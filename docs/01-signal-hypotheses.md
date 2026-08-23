# Signal Hypotheses & Economic Rationale

This document details the economic intuition, academic foundation, and market behavioral drivers behind each of the 5 quantitative signals.

---

## 1. Time-Series Momentum (TSM)
- **Hypothesis**: Assets with positive trailing 12-month returns tend to continue outperforming in the medium term due to behavioral biases.
- **Behavioral Drivers**:
  - **Anchoring & Disposition Effect**: Investors underreact to macroeconomic news, holding onto opinions too long and delaying price adjustment.
  - **Herd Behavior**: Institutional capital flows follow trends as managers benchmark against peer performance.
- **Mathematical Form**:
  $$S_{i,t} = \mathbb{I}\left(\frac{P_{i, t} - P_{i, t-252}}{P_{i, t-252}} > 0\right)$$

---

## 2. Cross-Sectional Momentum (CSM)
- **Hypothesis**: Relative ranking across a multi-asset universe isolates asset selection alpha independent of market-wide directional exposure.
- **Behavioral Drivers**:
  - **Capital Rotation**: Macro funds systematically rotate out of lagging asset classes into leading asset classes during structural regime shifts.
- **Selection Rule**: Equal-weight allocation to the top 20% (quintile) of assets ranked by 12-month performance.

---

## 3. Short-Term Reversal (STR)
- **Hypothesis**: Assets experiencing extreme negative short-term moves (5-day crash) suffer from temporary overreaction and liquidity depletion, producing a mean-reverting bounce.
- **Behavioral Drivers**:
  - **Panicked Forced Selling**: Margin calls and stop-loss triggers push prices below fundamental fair value.
  - **Market Maker Compensation**: Liquidity providers demand a discount to absorb imbalance.

---

## 4. Volatility-Scaled Momentum (VSM)
- **Hypothesis**: Standard momentum strategies risk taking excessive risk in high-volatility environments. Scaling position weights inversely by realized volatility stabilizes risk contribution.
- **Mathematical Form**:
  $$W_{i,t} \propto \frac{\mathbb{I}(R_{12m, i} > 0)}{\sigma_{20d, i}}$$

---

## 5. Equal-Weight Ensemble (ENS)
- **Hypothesis**: Combining non-correlated factor signals reduces strategy estimation error and dampens single-factor drawdown cycles.
