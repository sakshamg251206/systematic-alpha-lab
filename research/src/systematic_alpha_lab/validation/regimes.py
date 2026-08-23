import numpy as np
import pandas as pd
from typing import Dict, Any

from systematic_alpha_lab.backtest.metrics import calculate_sharpe_ratio, calculate_cagr


def classify_market_regimes(
    prices: pd.DataFrame,
    vix_threshold: float = 20.0
) -> pd.DataFrame:
    """
    Classify each daily bar into 6 market regimes:
    1. High Volatility (SPY 21-day annualized vol > 20%)
    2. Low Volatility (SPY 21-day annualized vol <= 20%)
    3. Rising Rates (IEF 21-day return < 0, i.e., bond price down => yield up)
    4. Falling Rates (IEF 21-day return >= 0, i.e., yield falling)
    5. Recession (NBER recognized recession windows: 2007-12 to 2009-06, 2020-02 to 2020-04)
    6. Expansion (Non-recession periods)

    Returns
    -------
    pd.DataFrame
        DataFrame of boolean/categorical regime flags per trading date.
    """
    dates = prices.index
    regime_df = pd.DataFrame(index=dates)

    # Volatility regime (SPY 21-day realized vol)
    if "SPY" in prices.columns:
        spy_ret = prices["SPY"].pct_change()
        spy_vol = spy_ret.rolling(21).std() * np.sqrt(252) * 100.0
        regime_df["high_vol"] = spy_vol > vix_threshold
        regime_df["low_vol"] = spy_vol <= vix_threshold
    else:
        regime_df["high_vol"] = False
        regime_df["low_vol"] = True

    # Rate regime (IEF 21-day price return)
    if "IEF" in prices.columns:
        ief_21d_ret = prices["IEF"].pct_change(21)
        regime_df["rising_rates"] = ief_21d_ret < 0.0 # Price drop => Yield rise
        regime_df["falling_rates"] = ief_21d_ret >= 0.0
    else:
        regime_df["rising_rates"] = False
        regime_df["falling_rates"] = True

    # Economic cycle regime (NBER historical recessions)
    recession_mask = pd.Series(False, index=dates)
    recession_windows = [
        ("2007-12-01", "2009-06-30"),
        ("2020-02-01", "2020-04-30")
    ]
    for start_r, end_r in recession_windows:
        recession_mask |= (dates >= pd.to_datetime(start_r)) & (dates <= pd.to_datetime(end_r))

    regime_df["recession"] = recession_mask
    regime_df["expansion"] = ~recession_mask

    return regime_df


def evaluate_regime_performance(
    backtest_df: pd.DataFrame,
    regimes_df: pd.DataFrame
) -> pd.DataFrame:
    """
    Evaluate strategy returns and Sharpe ratio across 6 market regimes.

    Returns
    -------
    pd.DataFrame
        Performance metrics per regime.
    """
    common_idx = backtest_df.index.intersection(regimes_df.index)
    bt_sub = backtest_df.loc[common_idx]
    reg_sub = regimes_df.loc[common_idx]

    regime_names = ["high_vol", "low_vol", "rising_rates", "falling_rates", "recession", "expansion"]
    records = []

    for reg in regime_names:
        mask = reg_sub[reg]
        reg_rets = bt_sub.loc[mask, "returns"]
        
        if len(reg_rets) > 0:
            sharpe = calculate_sharpe_ratio(reg_rets)
            mean_daily = reg_rets.mean() * 252 * 100
            ann_vol = reg_rets.std() * np.sqrt(252) * 100
            records.append({
                "regime": reg,
                "trading_days": len(reg_rets),
                "sharpe_ratio": round(sharpe, 3),
                "ann_return_pct": round(mean_daily, 2),
                "ann_volatility_pct": round(ann_vol, 2)
            })

    return pd.DataFrame(records)
