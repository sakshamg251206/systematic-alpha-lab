import json
import numpy as np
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
from systematic_alpha_lab.backtest.engine import run_backtest
from .train_test import evaluate_train_test_split
from .walk_forward import run_walk_forward_analysis
from .robustness import evaluate_parameter_robustness
from .regimes import classify_market_regimes, evaluate_regime_performance
from .crisis import evaluate_crisis_windows
from .classifier import generate_all_verdicts

DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parent.parent.parent.parent / "outputs" / "validation"


def run_full_validation_suite(
    output_dir: Union[str, Path] = DEFAULT_OUTPUT_DIR,
    cost_bps: float = 10.0
) -> Dict[str, Any]:
    """
    Run full validation suite across all 5 trading signals.
    Saves verdicts.json and validation metrics into research/outputs/validation/.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    print("Fetching universe dataset for validation suite...")
    raw_data = fetch_universe_data(force_reload=False)
    prices, inceptions = get_aligned_dataset(raw_data, universe_start_date="2006-01-03")
    regimes_df = classify_market_regimes(prices)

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

    evidence_map = {}

    for sig_name, raw_w in signals_map.items():
        print(f"Validating strategy: {sig_name}...")
        exec_w, turnover_series = apply_monthly_rebalance(raw_w, lag=1)
        bt_df, metrics = run_backtest(prices=prices, weights=exec_w, cost_bps=cost_bps)

        # Train/Test Split
        split_res = evaluate_train_test_split(prices=prices, weights=exec_w, cost_bps=cost_bps)
        
        # Crisis Analysis
        crisis_df = evaluate_crisis_windows(bt_df)
        crisis_df.to_csv(output_dir / f"crisis_{sig_name}.csv", index=False)

        # Regime Performance
        regime_perf = evaluate_regime_performance(bt_df, regimes_df)
        regime_perf.to_csv(output_dir / f"regimes_{sig_name}.csv", index=False)

        evidence_map[sig_name] = {
            "net_sharpe": metrics.get("Sharpe Ratio", 0.0),
            "net_cagr_pct": metrics.get("CAGR (%)", 0.0),
            "max_drawdown_pct": metrics.get("Max Drawdown (%)", 0.0),
            "turnover_ann_pct": metrics.get("Annualized Turnover (%)", 0.0),
            "is_sharpe": split_res.get("is_sharpe", 0.0),
            "oos_sharpe": split_res.get("oos_sharpe", 0.0),
            "sharpe_decay": split_res.get("sharpe_decay", 0.0),
            "cash_cagr_pct": 2.0
        }

    # Generate verdicts.json
    print("Generating programmatic verdicts...")
    verdicts = generate_all_verdicts(evidence_map, output_dir=output_dir)

    print(f"\nValidation suite completed! Verdicts saved to: {output_dir / 'verdicts.json'}")
    return verdicts


if __name__ == "__main__":
    run_full_validation_suite()
