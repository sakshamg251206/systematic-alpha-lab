# Project Specification: Systematic Alpha Research Lab

## Primary Research Question
Can simple, rule-based quantitative trading signals generate statistically robust, out-of-sample excess returns across a liquid 15-ETF multi-asset universe after accounting for execution lag, transaction costs, slippage, and market regime shifts over a 20-year historical horizon (2006–2026)?

---

## 15-ETF Asset Universe

The lab operates on 15 liquid Exchange-Traded Funds spanning four core asset classes:

| Ticker | Asset Name | Asset Class | Sub-Category | Inception Date |
| :--- | :--- | :--- | :--- | :---: |
| **SPY** | SPDR S&P 500 ETF Trust | Equities | US Large Cap | 2006-01-03 |
| **QQQ** | Invesco QQQ Trust | Equities | US Large Cap Tech | 2006-01-03 |
| **IWM** | iShares Russell 2000 ETF | Equities | US Small Cap | 2006-01-03 |
| **EFA** | iShares MSCI EAFE ETF | Equities | Developed International | 2006-01-03 |
| **EEM** | iShares MSCI Emerging Markets ETF | Equities | Emerging Markets | 2006-01-03 |
| **SHY** | iShares 1-3 Year Treasury Bond ETF | Fixed Income | Short-Term US Treasury | 2006-01-03 |
| **IEF** | iShares 7-10 Year Treasury Bond ETF | Fixed Income | Intermediate US Treasury | 2006-01-03 |
| **TLT** | iShares 20+ Year Treasury Bond ETF | Fixed Income | Long-Term US Treasury | 2006-01-03 |
| **TIP** | iShares TIPS Bond ETF | Fixed Income | Inflation-Protected Bonds | 2006-01-03 |
| **LQD** | iShares iBoxx $ Investment Grade Corporate | Fixed Income | Investment Grade Corporate | 2006-01-03 |
| **HYG** | iShares iBoxx $ High Yield Corporate | Fixed Income | High Yield Corporate | 2007-04-11 |
| **DBC** | Invesco DB Commodity Index | Commodities | Broad Commodities | 2006-02-06 |
| **GLD** | SPDR Gold Shares | Commodities | Precious Metals | 2006-01-03 |
| **BIL** | SPDR Bloomberg 1-3 Month T-Bill ETF | Cash Equivalent | Ultra-Short Treasury | 2007-05-30 |
| **SHV** | iShares Short Treasury Bond ETF | Cash Equivalent | Short Duration Treasury | 2007-01-11 |

---

## Trading Signals Evaluated

1. **Time-Series Momentum (`Momentum_TS`)**: 12-month return ($P_t / P_{t-252} - 1$) > 0.
2. **Cross-Sectional Momentum (`Momentum_CS`)**: Top quintile (20%) ranked by 12-month momentum.
3. **Short-Term Reversal (`Reversal_ST`)**: Bottom quintile (20%) ranked by 5-day trailing return.
4. **Volatility-Scaled Momentum (`Momentum_Vol`)**: Positive momentum scaled inversely by 20-day realized volatility ($1 / \sigma_{20d}$).
5. **Equal-Weight Ensemble (`Ensemble`)**: Average of position weights across the 4 strategies above.
