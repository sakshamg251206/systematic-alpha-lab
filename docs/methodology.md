# Quantitative Research Methodology & Architecture

## Overview
This systematic alpha research lab evaluates quantitative trading signals across a 15-ETF multi-asset universe spanning 2006 to the present (20+ years of historical data).

## 1. Asset Universe
The universe consists of 15 exchange-traded funds representing broad market asset classes:
- **US Equities**: SPY (S&P 500), QQQ (Nasdaq 100), IWM (Russell 2000)
- **International Equities**: EFA (MSCI EAFE Developed), EEM (MSCI Emerging Markets)
- **Fixed Income**: SHY (1-3Y Treasury), IEF (7-10Y Treasury), TLT (20+Y Treasury), TIP (TIPS Inflation), LQD (IG Corporate), HYG (High Yield Corporate)
- **Commodities**: DBC (Broad Commodities), GLD (Gold)
- **Cash Equivalents**: BIL (1-3M T-Bill), SHV (Short Duration Treasury)

### Universe Inception Rule
The universe calendar begins on **2006-01-03**. Assets established after this date enter the portfolio dynamically on their official inception dates:
- `HYG`: Inception 2007-04-11
- `BIL`: Inception 2007-05-30
- `SHV`: Inception 2007-01-11
- `DBC`: Inception 2006-02-06

Dates prior to an asset's inception date remain `NaN` (uninvestable), preventing lookahead bias or artificial backfill distortion.

---

## 2. Signal Formulations

### Signal 1: Time-Series Momentum (TSM)
Calculates trailing 12-month return skipping the most recent 1 month (21 trading days) to eliminate short-term mean-reversion noise:
$$S_{i,t} = \text{sign}\left(\frac{P_{i, t-21} - P_{i, t-252}}{P_{i, t-252}}\right)$$

### Signal 2: RSI Mean Reversion
Evaluates Relative Strength Index over a 14-day window:
$$S_{i,t} = \begin{cases} +1.0 & \text{if } \text{RSI}_{14} < 35 \\ -1.0 & \text{if } \text{RSI}_{14} > 65 \\ 0.0 & \text{otherwise} \end{cases}$$

### Signal 3: Cross-Sectional Momentum (CSM)
Ranks all available assets based on trailing 6-month returns ($R_{i, 126}$):
$$S_{i,t} = \begin{cases} +1.0 & \text{if Asset Rank} > 67^{\text{th}} \text{ percentile} \\ -1.0 & \text{if Asset Rank} < 33^{\text{rd}} \text{ percentile} \\ 0.0 & \text{otherwise} \end{cases}$$

### Signal 4: Volatility-Scaled Trend
Scales 50/200 moving average crossover positions inversely by realized 63-day volatility to achieve a target annualized volatility ($\sigma_{target} = 12\%$):
$$S_{i,t} = \text{sign}(\text{SMA}_{50} - \text{SMA}_{200}) \times \text{min}\left(2.0, \frac{\sigma_{target}}{\sigma_{63, i}}\right)$$

### Signal 5: Dual Moving Average Crossover
Normalized continuous moving average spread:
$$S_{i,t} = \text{clip}\left( \frac{\text{SMA}_{20} - \text{SMA}_{100}}{\text{std}_{252}(\text{SMA}_{20} - \text{SMA}_{100})}, -1.0, +1.0 \right)$$

---

## 3. Backtest Engine Architecture

- **Execution Lag**: 1 trading day ($t+1$ execution) to eliminate lookahead bias.
- **Transaction Costs**: 10 bps trade fee + 5 bps estimated slippage ($15\text{ bps total}$).
- **Rebalancing**: Daily position adjustment with turnover penalty.
- **Risk Metrics**: Sharpe, Sortino, Max Drawdown, Alpha, Beta vs SPY benchmark.
