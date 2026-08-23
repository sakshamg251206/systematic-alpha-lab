import numpy as np
import pandas as pd
from typing import Dict, Any, Optional, Tuple


class BacktestEngine:
    """
    Production-grade vector Backtest Engine with execution lag, 
    transaction costs, slippage, and performance analytics.
    """
    def __init__(
        self,
        initial_capital: float = 1000000.0,
        execution_lag: int = 1,
        transaction_cost_bps: float = 10.0,
        slippage_bps: float = 5.0,
        risk_free_rate: float = 0.02
    ):
        self.initial_capital = initial_capital
        self.execution_lag = execution_lag
        self.total_cost_bps = transaction_cost_bps + slippage_bps
        self.cost_pct = self.total_cost_bps / 10000.0
        self.risk_free_rate = risk_free_rate

    def run(
        self,
        prices: pd.DataFrame,
        signals: pd.DataFrame,
        benchmark_prices: Optional[pd.Series] = None
    ) -> Dict[str, Any]:
        """
        Execute backtest given aligned prices and raw signals.

        Returns
        -------
        Dict[str, Any]
            Detailed backtest results containing equity curves, positions, 
            turnover, and performance metrics.
        """
        # Align indices
        common_idx = prices.index.intersection(signals.index)
        prices = prices.loc[common_idx]
        signals = signals.loc[common_idx]

        # Asset daily simple returns
        asset_returns = prices.pct_change(fill_method=None).fillna(0.0)

        # Normalize raw signals to portfolio weights (equal weight or normalized by sum of absolute weights)
        abs_sum = signals.abs().sum(axis=1).replace(0, np.nan)
        weights = signals.div(abs_sum, axis=0).fillna(0.0)

        # Apply execution lag (e.g. 1-day lag to eliminate lookahead bias)
        executed_weights = weights.shift(self.execution_lag).fillna(0.0)

        # Calculate daily position turnover: delta_w = |w_t - w_{t-1}|
        weight_changes = executed_weights.diff().abs().fillna(0.0)
        daily_turnover = weight_changes.sum(axis=1)
        transaction_costs = daily_turnover * self.cost_pct

        # Gross portfolio return = sum(w_i * r_i)
        gross_returns = (executed_weights * asset_returns).sum(axis=1)

        # Net portfolio return = gross return - transaction costs
        net_returns = gross_returns - transaction_costs

        # Cumulative equity curve
        portfolio_value = self.initial_capital * (1.0 + net_returns).cumprod()

        # Benchmark return (if provided, e.g., SPY)
        bm_returns = benchmark_prices.loc[common_idx].pct_change().fillna(0.0) if benchmark_prices is not None else None
        bm_value = self.initial_capital * (1.0 + bm_returns).cumprod() if bm_returns is not None else None

        metrics = self._calculate_metrics(net_returns, portfolio_value, daily_turnover, bm_returns)

        return {
            "portfolio_value": portfolio_value,
            "net_returns": net_returns,
            "gross_returns": gross_returns,
            "executed_weights": executed_weights,
            "daily_turnover": daily_turnover,
            "transaction_costs": transaction_costs,
            "benchmark_value": bm_value,
            "benchmark_returns": bm_returns,
            "metrics": metrics
        }

    def _calculate_metrics(
        self,
        net_returns: pd.Series,
        portfolio_value: pd.Series,
        daily_turnover: pd.Series,
        bm_returns: Optional[pd.Series] = None
    ) -> Dict[str, float]:
        """Compute quantitative risk & performance metrics."""
        total_days = len(net_returns)
        if total_days == 0:
            return {}

        years = max(total_days / 252.0, 0.001)
        total_return = (portfolio_value.iloc[-1] / portfolio_value.iloc[0]) - 1.0
        cagr = ((1.0 + total_return) ** (1.0 / years)) - 1.0

        ann_vol = net_returns.std() * np.sqrt(252)
        rf_daily = self.risk_free_rate / 252.0
        excess_returns = net_returns - rf_daily
        
        sharpe = (excess_returns.mean() * np.sqrt(252)) / ann_vol if ann_vol > 0 else 0.0

        # Downside Deviation for Sortino
        downside_returns = excess_returns[excess_returns < 0]
        downside_std = downside_returns.std() * np.sqrt(252)
        sortino = (excess_returns.mean() * np.sqrt(252)) / downside_std if downside_std > 0 else 0.0

        # Drawdown calculation
        peak = portfolio_value.cummax()
        drawdown = (portfolio_value - peak) / peak
        max_drawdown = float(drawdown.min()) # Negative value e.g. -0.25 (-25%)

        # Win rate & Profit factor
        pos_rets = net_returns[net_returns > 0]
        neg_rets = net_returns[net_returns < 0]
        win_rate = len(pos_rets) / max(len(pos_rets) + len(neg_rets), 1)
        profit_factor = pos_rets.sum() / abs(neg_rets.sum()) if abs(neg_rets.sum()) > 0 else np.nan

        # Annualized turnover
        ann_turnover = daily_turnover.mean() * 252.0

        metrics = {
            "Total Return (%)": round(total_return * 100, 2),
            "CAGR (%)": round(cagr * 100, 2),
            "Annualized Volatility (%)": round(ann_vol * 100, 2),
            "Sharpe Ratio": round(sharpe, 3),
            "Sortino Ratio": round(sortino, 3),
            "Max Drawdown (%)": round(max_drawdown * 100, 2),
            "Win Rate (%)": round(win_rate * 100, 2),
            "Profit Factor": round(profit_factor, 2) if not np.isnan(profit_factor) else 0.0,
            "Annualized Turnover (%)": round(ann_turnover * 100, 2)
        }

        # Alpha and Beta relative to benchmark
        if bm_returns is not None:
            cov = net_returns.cov(bm_returns)
            bm_var = bm_returns.var()
            beta = cov / bm_var if bm_var > 0 else 0.0
            bm_cagr = ((1.0 + ((1.0 + bm_returns).prod() - 1.0)) ** (1.0 / years)) - 1.0
            alpha = cagr - (self.risk_free_rate + beta * (bm_cagr - self.risk_free_rate))
            metrics["Beta vs Benchmark"] = round(beta, 3)
            metrics["Alpha (%)"] = round(alpha * 100, 2)

        return metrics
