import os
import json
import pandas as pd
from pathlib import Path
from typing import Dict, Any, Union

from research.data.fetcher import fetch_universe_data, get_aligned_dataset
from systematic_alpha_lab.signals import (
    compute_ts_momentum,
    compute_cs_momentum_weights,
    compute_st_reversal_weights,
    compute_vol_scaled_momentum_weights,
    compute_ensemble_weights
)
from systematic_alpha_lab.portfolio import apply_monthly_rebalance
from .engine import run_backtest
from .benchmarks import run_all_benchmarks

DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parent.parent.parent.parent / "outputs" / "backtests"


def run_full_lab_backtest_suite(
    output_dir: Union[str, Path] = DEFAULT_OUTPUT_DIR,
    initial_capital: float = 100000.0,
    cost_bps: float = 10.0,
    rebalance_frequency: str = "monthly"
) -> Dict[str, Any]:
    """
    Run backtest suite across 5 trading signals and 4 benchmarks over 20 years of ETF data.
    Saves outputs to research/outputs/backtests/.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    print("Fetching 15 ETF universe dataset...")
    raw_data = fetch_universe_data(force_reload=False)
    prices, inceptions = get_aligned_dataset(raw_data, universe_start_date="2006-01-03")

    # Generate daily weights for the 5 signal strategies
    print("Generating signal weights...")
    _, _, w_ts = compute_ts_momentum(prices, lookback=252, lag=1)
    _, w_cs = compute_cs_momentum_weights(prices, lookback=252, top_quantile=0.20, lag=1)
    _, w_rev = compute_st_reversal_weights(prices, lookback=5, bottom_quantile=0.20, lag=1)
    _, w_vol = compute_vol_scaled_momentum_weights(prices, ts_lookback=252, vol_lookback=20, lag=1)
    w_ens, _ = compute_ensemble_weights(prices, lag=1)

    signals_map = {
        "Momentum_TS": w_ts,
        "Momentum_CS": w_cs,
        "Reversal_ST": w_rev,
        "Momentum_Vol": w_vol,
        "Ensemble": w_ens
    }

    all_results = {}
    summary_metrics = {}

    # Run signal backtests
    for sig_name, raw_w in signals_map.items():
        print(f"Running strategy backtest: {sig_name}...")
        
        # Apply monthly rebalancing if requested
        if rebalance_frequency == "monthly":
            exec_w, turnover = apply_monthly_rebalance(raw_w, lag=1)
        else:
            exec_w = raw_w
            
        bt_df, metrics = run_backtest(
            prices=prices,
            weights=exec_w,
            initial_capital=initial_capital,
            cost_bps=cost_bps
        )

        csv_file = output_dir / f"backtest_{sig_name}.csv"
        bt_df.to_csv(csv_file, index=False)

        all_results[sig_name] = {
            "df": bt_df,
            "metrics": metrics
        }
        summary_metrics[sig_name] = metrics

    # Run benchmark backtests
    print("Running benchmark portfolio backtests...")
    bm_results = run_all_benchmarks(prices=prices, initial_capital=initial_capital, cost_bps=0.0)
    
    for bm_name, bm_data in bm_results.items():
        csv_file = output_dir / f"benchmark_{bm_name}.csv"
        bm_data["df"].to_csv(csv_file, index=False)
        
        all_results[bm_name] = bm_data
        summary_metrics[bm_name] = bm_data["metrics"]

    # Export summary CSV & JSON
    summary_df = pd.DataFrame(summary_metrics).T
    summary_df.to_csv(output_dir / "summary_metrics.csv")

    summary_json_file = output_dir / "summary_metrics.json"
    with open(summary_json_file, "w") as f:
        json.dump(summary_metrics, f, indent=2)

    print(f"\nAll backtest results successfully exported to: {output_dir}")
    return all_results


if __name__ == "__main__":
    run_full_lab_backtest_suite()
