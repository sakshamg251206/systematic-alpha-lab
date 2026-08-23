import numpy as np
import pandas as pd
from typing import Dict, Any

from .base import BaseSignal


class TimeSeriesMomentum(BaseSignal):
    """
    Signal 1: Time-Series Momentum (TSM)
    Measures 12-month return skipping the most recent 1 month to avoid short-term reversals.
    """
    def __init__(self, params: Dict[str, Any]):
        super().__init__("Time-Series Momentum", params)
        self.lookback = params.get("lookback_days", 252)
        self.skip_recent = params.get("skip_recent_days", 21)

    def generate_signals(self, prices: pd.DataFrame) -> pd.DataFrame:
        past_prices = prices.shift(self.skip_recent)
        lookback_prices = prices.shift(self.lookback)
        ts_returns = (past_prices - lookback_prices) / lookback_prices
        
        # Signal is sign of momentum (+1 for positive trend, -1 for negative trend)
        signals = np.sign(ts_returns).astype(float)
        # Retain NaNs for uninvestable / pre-inception periods
        signals[prices.isna()] = np.nan
        return signals


class RSIMeanReversion(BaseSignal):
    """
    Signal 2: RSI Mean Reversion
    Relative Strength Index (RSI). Long when oversold (<35), Short when overbought (>65).
    """
    def __init__(self, params: Dict[str, Any]):
        super().__init__("RSI Mean Reversion", params)
        self.period = params.get("rsi_period", 14)
        self.oversold = params.get("oversold", 35)
        self.overbought = params.get("overbought", 65)

    def generate_signals(self, prices: pd.DataFrame) -> pd.DataFrame:
        delta = prices.diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)
        
        avg_gain = gain.rolling(window=self.period, min_periods=self.period).mean()
        avg_loss = loss.rolling(window=self.period, min_periods=self.period).mean()
        
        rs = avg_gain / (avg_loss.replace(0, np.nan))
        rsi = 100 - (100 / (1 + rs))

        signals = pd.DataFrame(0.0, index=prices.index, columns=prices.columns)
        signals[rsi < self.oversold] = 1.0
        signals[rsi > self.overbought] = -1.0
        
        signals[prices.isna()] = np.nan
        return signals


class CrossSectionalMomentum(BaseSignal):
    """
    Signal 3: Cross-Sectional Momentum (CSM)
    Ranks ETFs relative to each other based on trailing returns.
    Long top quantile (top 33%), Short/Out bottom quantile (bottom 33%).
    """
    def __init__(self, params: Dict[str, Any]):
        super().__init__("Cross-Sectional Momentum", params)
        self.lookback = params.get("lookback_days", 126)
        self.top_quantile = params.get("top_quantile", 0.33)
        self.bottom_quantile = params.get("bottom_quantile", 0.33)

    def generate_signals(self, prices: pd.DataFrame) -> pd.DataFrame:
        ret = prices.pct_change(self.lookback, fill_method=None)
        
        # Cross-sectional ranking row-by-row
        ranks = ret.rank(axis=1, pct=True)
        
        signals = pd.DataFrame(0.0, index=prices.index, columns=prices.columns)
        signals[ranks > (1.0 - self.top_quantile)] = 1.0
        signals[ranks < self.bottom_quantile] = -1.0
        
        signals[prices.isna()] = np.nan
        return signals


class VolatilityScaledTrend(BaseSignal):
    """
    Signal 4: Volatility-Scaled Trend
    Uses Moving Average direction scaled inversely by asset realized volatility to target steady risk.
    """
    def __init__(self, params: Dict[str, Any]):
        super().__init__("Volatility-Scaled Trend", params)
        self.fast_ma = params.get("fast_ma", 50)
        self.slow_ma = params.get("slow_ma", 200)
        self.target_vol = params.get("target_vol", 0.12)
        self.vol_lookback = params.get("vol_lookback", 63)

    def generate_signals(self, prices: pd.DataFrame) -> pd.DataFrame:
        fast = prices.rolling(self.fast_ma, min_periods=self.fast_ma).mean()
        slow = prices.rolling(self.slow_ma, min_periods=self.slow_ma).mean()
        
        raw_trend = np.sign(fast - slow)
        
        daily_ret = prices.pct_change(fill_method=None)
        ann_vol = daily_ret.rolling(self.vol_lookback, min_periods=self.vol_lookback).std() * np.sqrt(252)
        
        # Volatility sizing factor
        vol_scalar = (self.target_vol / ann_vol.replace(0, np.nan)).clip(upper=2.0)
        
        signals = raw_trend * vol_scalar
        signals[prices.isna()] = np.nan
        return signals


class MACrossover(BaseSignal):
    """
    Signal 5: Dual Moving Average Crossover
    Continuous signal proportional to normalized distance between fast and slow moving averages.
    """
    def __init__(self, params: Dict[str, Any]):
        super().__init__("Dual Moving Average Crossover", params)
        self.fast_period = params.get("fast_period", 20)
        self.slow_period = params.get("slow_period", 100)

    def generate_signals(self, prices: pd.DataFrame) -> pd.DataFrame:
        fast = prices.rolling(self.fast_period, min_periods=self.fast_period).mean()
        slow = prices.rolling(self.slow_period, min_periods=self.slow_period).mean()
        
        diff = (fast - slow) / slow
        rolling_std = diff.rolling(252, min_periods=50).std().replace(0, np.nan)
        
        signals = (diff / rolling_std).clip(lower=-1.0, upper=1.0)
        signals[prices.isna()] = np.nan
        return signals
