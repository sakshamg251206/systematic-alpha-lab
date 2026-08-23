import numpy as np
import pandas as pd
import pytest

from research.data.fetcher import fetch_universe_data, get_aligned_dataset
from research.signals import TimeSeriesMomentum
from research.backtest import BacktestEngine


@pytest.fixture(scope="module")
def market_data():
    univ_data = fetch_universe_data(force_reload=False)
    aligned_prices, _ = get_aligned_dataset(univ_data, universe_start_date="2006-01-03")
    return aligned_prices


def test_backtest_execution_lag_and_metrics(market_data):
    """Verify BacktestEngine computes risk metrics and applies execution lag."""
    signal_gen = TimeSeriesMomentum({"lookback_days": 252, "skip_recent_days": 21})
    signals = signal_gen.generate_signals(market_data)

    engine = BacktestEngine(
        initial_capital=1000000.0,
        execution_lag=1,
        transaction_cost_bps=10.0,
        slippage_bps=5.0
    )

    results = engine.run(prices=market_data, signals=signals, benchmark_prices=market_data["SPY"])

    assert "portfolio_value" in results
    assert "metrics" in results
    
    metrics = results["metrics"]
    assert "Sharpe Ratio" in metrics
    assert "CAGR (%)" in metrics
    assert "Max Drawdown (%)" in metrics
    assert "Annualized Turnover (%)" in metrics
    assert "Beta vs Benchmark" in metrics

    # Portfolio value starts at initial capital
    assert results["portfolio_value"].iloc[0] == 1000000.0
    
    # Portfolio weights shift by 1 day lag
    executed_w = results["executed_weights"]
    assert executed_w.iloc[0].sum() == 0.0 # First day no execution due to lag 1
