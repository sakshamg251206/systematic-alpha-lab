"""Market-data download, caching and calendar alignment."""

from __future__ import annotations

import logging
from collections.abc import Iterable
from pathlib import Path

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

OHLCV_COLUMNS = ["Open", "High", "Low", "Close", "Volume"]


class DataError(RuntimeError):
    """Raised when market data is missing, unreadable or fails sanity checks."""


def cache_path(raw_dir: Path, ticker: str) -> Path:
    return Path(raw_dir) / f"{ticker.upper()}.csv"


def download_ticker(ticker: str, start: str, end: str | None = None) -> pd.DataFrame:
    """Download split/dividend-adjusted daily OHLCV bars from Yahoo Finance."""
    try:
        import yfinance as yf
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise DataError("yfinance is required to download data: pip install yfinance") from exc

    df = yf.download(ticker, start=start, end=end, auto_adjust=True, progress=False, threads=False)
    if df is None or df.empty:
        raise DataError(f"Yahoo Finance returned no data for {ticker}")

    # Newer yfinance versions return (field, ticker) MultiIndex columns.
    if isinstance(df.columns, pd.MultiIndex):
        level = 1 if ticker in df.columns.get_level_values(1) else 0
        df = df.xs(ticker, level=level, axis=1) if level == 1 else df.droplevel(1, axis=1)

    df.index = pd.to_datetime(df.index).tz_localize(None)
    df.index.name = "Date"
    return df.sort_index()[[c for c in OHLCV_COLUMNS if c in df.columns]]


def read_cached_ticker(raw_dir: Path, ticker: str) -> pd.DataFrame:
    path = cache_path(raw_dir, ticker)
    if not path.exists():
        raise DataError(f"No cached data for {ticker} at {path}. Run `alpha-lab fetch` to download it.")
    df = pd.read_csv(path, index_col=0, parse_dates=True)
    df.index = pd.to_datetime(df.index)
    df.index.name = "Date"
    if df.index.has_duplicates:
        raise DataError(f"{path.name} contains duplicate dates")
    return df.sort_index()


def load_universe(
    tickers: Iterable[str],
    raw_dir: Path,
    *,
    refresh: bool = False,
    start: str = "2006-01-03",
    end: str | None = None,
) -> dict[str, pd.DataFrame]:
    """Return OHLCV frames per ticker, downloading only when ``refresh`` is set
    or a cache file is missing."""
    raw_dir = Path(raw_dir)
    raw_dir.mkdir(parents=True, exist_ok=True)
    frames: dict[str, pd.DataFrame] = {}
    for ticker in tickers:
        path = cache_path(raw_dir, ticker)
        if refresh or not path.exists():
            logger.info("Downloading %s from Yahoo Finance", ticker)
            df = download_ticker(ticker, start=start, end=end)
            df.to_csv(path)
            frames[ticker] = df
        else:
            frames[ticker] = read_cached_ticker(raw_dir, ticker)
    return frames


def align_prices(
    frames: dict[str, pd.DataFrame],
    start: str,
    end: str | None = None,
    price_field: str = "Close",
) -> pd.DataFrame:
    """Build a wide (date x ticker) price matrix on a common trading calendar.

    * The calendar is the union of all trading dates in ``[start, end]``.
    * Before an ETF's first valid price the column stays NaN (not investable);
      no back-filling, so no asset is ever traded before it existed.
    * After inception, isolated missing bars are forward-filled (a stale price
      implies a zero return for that day rather than a gap).
    """
    start_ts = pd.Timestamp(start)
    end_ts = pd.Timestamp(end) if end else None

    columns: dict[str, pd.Series] = {}
    for ticker, df in frames.items():
        if price_field not in df.columns:
            raise DataError(f"{ticker}: price field '{price_field}' not found")
        series = df[price_field].astype(float)
        series = series[series.index >= start_ts]
        if end_ts is not None:
            series = series[series.index <= end_ts]
        columns[ticker] = series

    prices = pd.DataFrame(columns).sort_index()
    if prices.empty:
        raise DataError("No price data in the requested date range")

    for ticker in prices.columns:
        first_valid = prices[ticker].first_valid_index()
        if first_valid is None:
            raise DataError(f"{ticker} has no valid prices after {start}")
        post = prices.index >= first_valid
        prices.loc[post, ticker] = prices.loc[post, ticker].ffill()

    prices.index.name = "Date"
    return prices


def inception_dates(prices: pd.DataFrame) -> dict[str, pd.Timestamp]:
    """First date with a valid price for each column."""
    return {col: prices[col].first_valid_index() for col in prices.columns}


def compute_returns(prices: pd.DataFrame, method: str = "simple") -> pd.DataFrame:
    """Daily returns. The inception bar and pre-inception bars are NaN."""
    if method == "simple":
        return prices.pct_change(fill_method=None)
    if method == "log":
        return np.log(prices / prices.shift(1))
    raise ValueError(f"Unsupported return method: {method}")
