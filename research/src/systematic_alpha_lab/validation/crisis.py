import numpy as np
import pandas as pd
from typing import Dict, List, Any, Tuple

from systematic_alpha_lab.backtest.metrics import calculate_max_drawdown


HISTORICAL_CRISIS_WINDOWS = {
    "2008-09 GFC": ("2008-01-01", "2009-03-31"),
    "2010 Flash Crash": ("2010-04-26", "2010-07-02"),
    "2015-16 China/Energy Shock": ("2015-08-01", "2016-02-29"),
    "2018 Q4 Fed Selloff": ("2018-10-01", "2018-12-31"),
    "2020 COVID Crash": ("2020-02-19", "2020-03-23"),
    "2022 Inflation & Rate Hikes": ("2022-01-01", "2022-12-31")
}


def calculate_recovery_days(nav_series: pd.Series) -> int:
    """Calculate days taken for NAV to recover back to pre-crisis peak."""
    if len(nav_series) < 2:
        return 0
    peak = nav_series.iloc[0]
    for i, val in enumerate(nav_series.iloc[1:], start=1):
        if val >= peak:
            return i
    return len(nav_series) # Not fully recovered within window


def evaluate_crisis_windows(
    backtest_df: pd.DataFrame,
    crisis_dict: Dict[str, Tuple[str, str]] = HISTORICAL_CRISIS_WINDOWS
) -> pd.DataFrame:
    """
    Evaluates strategy performance, max drawdown, and recovery time during historical crisis periods.

    Returns
    -------
    pd.DataFrame
        Crisis performance summary table.
    """
    df = backtest_df.copy()
    df.index = pd.to_datetime(df["date"])

    records = []
    for crisis_name, (start_d, end_d) in crisis_dict.items():
        sub_df = df[(df.index >= pd.to_datetime(start_d)) & (df.index <= pd.to_datetime(end_d))]
        if sub_df.empty:
            continue

        nav = sub_df["nav"]
        max_dd = calculate_max_drawdown(nav)
        tot_ret = ((nav.iloc[-1] / nav.iloc[0]) - 1.0) * 100.0
        rec_days = calculate_recovery_days(nav)

        records.append({
            "crisis_event": crisis_name,
            "start_date": start_d,
            "end_date": end_d,
            "total_return_pct": round(tot_ret, 2),
            "max_drawdown_pct": round(max_dd * 100, 2),
            "recovery_days": rec_days
        })

    return pd.DataFrame(records)
