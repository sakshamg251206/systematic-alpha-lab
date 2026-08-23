import json
import numpy as np
import pandas as pd
from pathlib import Path

from research.data.fetcher import fetch_universe_data, get_aligned_dataset, get_inception_dates
from research.data.provenance import record_provenance, get_latest_provenance
from research.signals import (
    TimeSeriesMomentum,
    RSIMeanReversion,
    CrossSectionalMomentum,
    VolatilityScaledTrend,
    MACrossover
)
from research.backtest import BacktestEngine


def run_all_experiments(output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("Loading universe data...")
    univ_data = fetch_universe_data(force_reload=False)
    prices, inceptions = get_aligned_dataset(univ_data, universe_start_date="2006-01-03")
    prov_record = record_provenance()

    signals_map = {
        "TS_Momentum": TimeSeriesMomentum({"lookback_days": 252, "skip_recent_days": 21}),
        "RSI_Reversion": RSIMeanReversion({"rsi_period": 14, "oversold": 35, "overbought": 65}),
        "CS_Momentum": CrossSectionalMomentum({"lookback_days": 126, "top_quantile": 0.33, "bottom_quantile": 0.33}),
        "Vol_Scaled_Trend": VolatilityScaledTrend({"fast_ma": 50, "slow_ma": 200, "target_vol": 0.12}),
        "MA_Crossover": MACrossover({"fast_period": 20, "slow_period": 100})
    }

    engine = BacktestEngine(
        initial_capital=100000.0,
        execution_lag=1,
        transaction_cost_bps=10.0,
        slippage_bps=5.0,
        risk_free_rate=0.02
    )

    benchmark_series = prices["SPY"]
    results_export = {}
    
    # Subsample equity curves for web performance (monthly or 5-day step for fast chart rendering)
    date_strs = prices.index.strftime("%Y-%m-%d").tolist()
    subsample_step = 5

    for name, sig_obj in signals_map.items():
        print(f"Executing signal backtest: {name}...")
        sig_matrix = sig_obj.generate_signals(prices)
        bt_res = engine.run(prices=prices, signals=sig_matrix, benchmark_prices=benchmark_series)
        
        eq_curve = bt_res["portfolio_value"]
        drawdown = (eq_curve - eq_curve.cummax()) / eq_curve.cummax()

        results_export[name] = {
            "metrics": bt_res["metrics"],
            "equity_curve": eq_curve.iloc[::subsample_step].tolist(),
            "drawdown": (drawdown * 100).iloc[::subsample_step].tolist()
        }

    # Benchmark SPY equity curve
    bm_eq = (100000.0 * (1.0 + benchmark_series.pct_change().fillna(0.0)).cumprod())
    bm_dd = (bm_eq - bm_eq.cummax()) / bm_eq.cummax()
    
    results_export["SPY_Benchmark"] = {
        "metrics": {
            "Total Return (%)": round(((bm_eq.iloc[-1]/bm_eq.iloc[0]) - 1)*100, 2),
            "CAGR (%)": round((((bm_eq.iloc[-1]/bm_eq.iloc[0]) ** (1.0/(len(prices)/252.0))) - 1)*100, 2),
            "Annualized Volatility (%)": round(benchmark_series.pct_change().std() * np.sqrt(252) * 100, 2),
            "Sharpe Ratio": round((benchmark_series.pct_change().mean()*252 - 0.02) / (benchmark_series.pct_change().std()*np.sqrt(252)), 3),
            "Max Drawdown (%)": round(bm_dd.min() * 100, 2),
            "Beta vs Benchmark": 1.0,
            "Alpha (%)": 0.0
        },
        "equity_curve": bm_eq.iloc[::subsample_step].tolist(),
        "drawdown": (bm_dd * 100).iloc[::subsample_step].tolist()
    }

    subsampled_dates = date_strs[::subsample_step]

    # Asset Universe Metadata export
    etf_info = []
    for ticker, df in univ_data.items():
        inc_date = inceptions[ticker].strftime("%Y-%m-%d")
        col_prices = prices[ticker].dropna()
        tot_ret = ((col_prices.iloc[-1] / col_prices.iloc[0]) - 1.0) * 100
        ann_vol = col_prices.pct_change().std() * np.sqrt(252) * 100
        
        etf_info.append({
            "ticker": ticker,
            "inception_date": inc_date,
            "total_bars": len(df),
            "total_return_pct": round(tot_ret, 2),
            "ann_volatility_pct": round(ann_vol, 2),
            "latest_price": round(col_prices.iloc[-1], 2),
            "sha256": prov_record["ticker_provenance"][ticker]["sha256_hash"][:16] + "..."
        })

    web_payload = {
        "dates": subsampled_dates,
        "signals": results_export,
        "universe_summary": etf_info,
        "provenance": prov_record
    }

    out_file = output_dir / "web_data.json"
    with open(out_file, "w") as f:
        json.dump(web_payload, f, indent=2)

    print(f"Backtest experiment results exported to: {out_file}")


if __name__ == "__main__":
    web_data_dir = Path(__file__).resolve().parent.parent / "web" / "data"
    run_all_experiments(web_data_dir)
