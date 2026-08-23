import numpy as np
import pandas as pd
from typing import Tuple, Dict, Any, Optional


def compute_ts_momentum(
    prices: pd.DataFrame,
    lookback: int = 252,
    lag: int = 1
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Time-Series Momentum Strategy.
    
    Holds assets where trailing 12-month return (252 trading days) > 0.
    
    Parameters
    ----------
    prices : pd.DataFrame
        Wide DataFrame of asset prices (index: Date, columns: Tickers).
    lookback : int
        Lookback window in trading days (default 252).
    lag : int
        Execution lag in trading days (default 1 to prevent lookahead bias).
        
    Returns
    -------
    Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]
        - signal_values: Trailing 12-month returns at time t.
        - binary_positions: Lagged position indicator (1 if R_12m > 0 else 0) at t+lag.
        - portfolio_weights: Normalized equal-weight portfolio (sum to 1 or 0 for cash).
    """
    # Trailing 12-month return through time t
    lookback_prices = prices.shift(lookback)
    returns_12m = (prices - lookback_prices) / lookback_prices
    
    # Raw binary signal at time t (1 if > 0 else 0)
    raw_positions = (returns_12m > 0.0).astype(float)
    raw_positions[returns_12m.isna()] = np.nan
    
    # Apply execution lag (shift by lag=1 day to get position at t+1)
    lagged_signals = returns_12m.shift(lag)
    lagged_positions = raw_positions.shift(lag).fillna(0.0)
    
    # Ensure pre-inception prices remain 0 weight
    lagged_positions[prices.isna()] = 0.0
    
    # Equal-weight portfolio allocation (cash fallback when 0 assets qualify)
    active_counts = lagged_positions.sum(axis=1).replace(0, np.nan)
    portfolio_weights = lagged_positions.div(active_counts, axis=0).fillna(0.0)
    
    return lagged_signals, lagged_positions, portfolio_weights


def get_ts_momentum_dataframe(
    prices: pd.DataFrame,
    lookback: int = 252,
    lag: int = 1
) -> pd.DataFrame:
    """
    Returns long DataFrame with columns: date, ticker, signal_value, position (1 or 0).
    """
    signals, positions, _ = compute_ts_momentum(prices, lookback=lookback, lag=lag)
    
    records = []
    for date in prices.index:
        for ticker in prices.columns:
            sig_val = signals.loc[date, ticker]
            pos_val = positions.loc[date, ticker]
            if not np.isnan(sig_val):
                records.append({
                    "date": date,
                    "ticker": ticker,
                    "signal_value": float(sig_val),
                    "position": int(pos_val)
                })
                
    df_res = pd.DataFrame(records)
    if df_res.empty:
        return pd.DataFrame(columns=["date", "ticker", "signal_value", "position"])
    return df_res
