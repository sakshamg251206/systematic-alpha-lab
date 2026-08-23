import os
import json
import shutil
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
from systematic_alpha_lab.backtest.costs import TransactionCostModel
from systematic_alpha_lab.validation.classifier import generate_all_verdicts, classify_signal_verdict
from systematic_alpha_lab.validation.train_test import evaluate_train_test_split

DEFAULT_JSON_DIR = Path(__file__).resolve().parent.parent.parent.parent / "outputs" / "json"
DEFAULT_WEB_PUBLIC_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent / "web" / "public" / "research-data"
DEFAULT_WEB_DATA_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent / "web" / "data"


def generate_website_json_files(
    json_dir: Union[str, Path] = DEFAULT_JSON_DIR,
    web_public_dir: Union[str, Path] = DEFAULT_WEB_PUBLIC_DIR,
    web_data_dir: Union[str, Path] = DEFAULT_WEB_DATA_DIR
) -> Dict[str, Path]:
    """
    Generates structured JSON assets for website consumption:
    - summary.json
    - equity-curves.json
    - verdicts.json
    - cost-sensitivity.json

    Saves to research/outputs/json/ and syncs to web/public/research-data/ and web/data/.
    """
    json_dir = Path(json_dir)
    web_public_dir = Path(web_public_dir)
    web_data_dir = Path(web_data_dir)

    json_dir.mkdir(parents=True, exist_ok=True)
    web_public_dir.mkdir(parents=True, exist_ok=True)
    web_data_dir.mkdir(parents=True, exist_ok=True)

    print("Fetching universe dataset for web JSON generation...")
    raw_data = fetch_universe_data(force_reload=False)
    prices, inceptions = get_aligned_dataset(raw_data, universe_start_date="2006-01-03")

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

    subsample_step = 5
    date_strs = prices.index.strftime("%Y-%m-%d").tolist()
    subsampled_dates = date_strs[::subsample_step]

    summary_data = {}
    equity_curves_data = {"dates": subsampled_dates, "curves": {}}
    cost_sensitivity_data = {"bps_levels": [1, 5, 10, 25], "curves": {}}
    evidence_map = {}

    cost_model = TransactionCostModel(default_bps=10.0)

    for sig_name, raw_w in signals_map.items():
        exec_w, turnover_series = apply_monthly_rebalance(raw_w, lag=1)
        bt_df, metrics = run_backtest(prices=prices, weights=exec_w, cost_bps=10.0)

        # Summary entry
        summary_data[sig_name] = metrics

        # Subsampled equity curve
        nav_subsampled = bt_df["nav"].iloc[::subsample_step].tolist()
        equity_curves_data["curves"][sig_name] = nav_subsampled

        # Cost sensitivity curves (1, 5, 10, 25 bps)
        gross_rets = (exec_w * prices.pct_change(fill_method=None).fillna(0.0)).sum(axis=1)
        cost_scenarios = cost_model.evaluate_cost_sensitivity(gross_rets, turnover_series, bps_list=[1.0, 5.0, 10.0, 25.0])
        
        sig_cost_curves = {}
        for bps, net_ret_series in cost_scenarios.items():
            nav_scenario = (100000.0 * (1.0 + net_ret_series).cumprod()).iloc[::subsample_step].tolist()
            sig_cost_curves[f"{int(bps)}bps"] = nav_scenario
        cost_sensitivity_data["curves"][sig_name] = sig_cost_curves

        # Evidence for verdict
        split_res = evaluate_train_test_split(prices=prices, weights=exec_w, cost_bps=10.0)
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

    # Generate verdicts JSON
    verdicts_data = {}
    for sig_name, ev in evidence_map.items():
        v, r = classify_signal_verdict(ev)
        verdicts_data[sig_name] = {
            "verdict": v,
            "evidence": ev,
            "reasoning": r
        }

    # Write files to research/outputs/json/
    files_written = {}

    summary_path = json_dir / "summary.json"
    with open(summary_path, "w") as f:
        json.dump(summary_data, f, indent=2)
    files_written["summary"] = summary_path

    eq_path = json_dir / "equity-curves.json"
    with open(eq_path, "w") as f:
        json.dump(equity_curves_data, f, indent=2)
    files_written["equity-curves"] = eq_path

    verdicts_path = json_dir / "verdicts.json"
    with open(verdicts_path, "w") as f:
        json.dump(verdicts_data, f, indent=2)
    files_written["verdicts"] = verdicts_path

    costs_path = json_dir / "cost-sensitivity.json"
    with open(costs_path, "w") as f:
        json.dump(cost_sensitivity_data, f, indent=2)
    files_written["cost-sensitivity"] = costs_path

    # Sync to web/public/research-data/ and web/data/
    for name, src_p in files_written.items():
        shutil.copy(src_p, web_public_dir / src_p.name)
        shutil.copy(src_p, web_data_dir / src_p.name)

    print(f"Website JSON assets exported to: {json_dir} and synced to web directories.")
    return files_written
