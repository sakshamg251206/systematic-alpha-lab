# Verdict Criteria & Classification Thresholds

All trading signals are programmatically classified into one of three final verdicts based strictly on empirical evidence (**NEVER** hand-assigned).

---

## Verdict Thresholds

### ✅ SURVIVED
A strategy receives a **SURVIVED** verdict ONLY if it satisfies ALL five conditions:
1. **Net Sharpe Ratio**: $\ge 0.50$ (after transaction costs & slippage)
2. **Net CAGR**: $>$ Cash Benchmark ($2.0\%$)
3. **Maximum Drawdown**: $< 25.0\%$
4. **Annualized Turnover**: $< 8.0\times$ (portfolio value traded per year)
5. **Out-of-Sample Sharpe (2017+)**: $\ge 0.30$

---

### ⚠️ CONDITIONAL
A strategy receives a **CONDITIONAL** verdict if:
1. Net Sharpe is between **0.40** and **0.50**, OR
2. Max Drawdown exceeds $25\%$, OR
3. Strategy generates alpha strictly in specific market regimes (e.g. High Vol or Recession).

---

### ❌ REJECTED
A strategy receives a **REJECTED** verdict if ANY of the following failure criteria occur:
1. **Net Sharpe Ratio**: $< 0.40$
2. **Annualized Turnover**: $> 10.0\times$ (excessive transaction cost drag)
3. **Out-of-Sample Sharpe (2017+)**: $< 0.20$ (severe out-of-sample decay)
