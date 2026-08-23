import os
import yaml
import numpy as np
import pandas as pd
import yfinance as yf
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

DEFAULT_CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"
DEFAULT_RAW_DIR = Path(__file__).resolve().parent / "raw"


def load_yaml_config(config_path: Union[str, Path]) -> dict:
    """Load YAML configuration file safely."""
    path = Path(config_path)
    if not path.is_absolute():
        path = DEFAULT_CONFIG_DIR / path
    
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")
        
    with open(path, "r") as f:
        return yaml.safe_load(f)


def fetch_single_etf(
    ticker: str,
    start_date: str = "2006-01-03",
    end_date: Optional[str] = None,
    auto_adjust: bool = True,
    raw_dir: Union[str, Path] = DEFAULT_RAW_DIR,
    force_reload: bool = False
) -> pd.DataFrame:
    """
    Fetch historical market data for a single ETF from Yahoo Finance or local cache.

    Parameters
    ----------
    ticker : str
        ETF ticker symbol (e.g. 'SPY')
    start_date : str
        Start date in YYYY-MM-DD format
    end_date : Optional[str]
        End date in YYYY-MM-DD format (defaults to current date if None)
    auto_adjust : bool
        Whether to adjust OHLC for dividends and stock splits
    raw_dir : Union[str, Path]
        Directory to store raw CSV cached files
    force_reload : bool
        If True, ignore cache and re-download from Yahoo Finance

    Returns
    -------
    pd.DataFrame
        DataFrame indexed by Date with standard columns: Open, High, Low, Close, Volume
    """
    raw_dir = Path(raw_dir)
    raw_dir.mkdir(parents=True, exist_ok=True)
    cache_file = raw_dir / f"{ticker.upper()}.csv"

    if cache_file.exists() and not force_reload:
        df = pd.read_csv(cache_file, index_col=0, parse_dates=True)
        df.index = pd.to_datetime(df.index)
        df.index.name = "Date"
        return df

    # Download from Yahoo Finance
    df = yf.download(
        ticker.upper(),
        start=start_date,
        end=end_date,
        auto_adjust=auto_adjust,
        progress=False
    )

    if df.empty:
        raise ValueError(f"No data returned from Yahoo Finance for ticker: {ticker}")

    # Handle MultiIndex columns returned by newer yfinance versions
    if isinstance(df.columns, pd.MultiIndex):
        if ticker.upper() in df.columns.get_level_values(1):
            df = df.xs(ticker.upper(), level=1, axis=1)
        else:
            df.columns = df.columns.get_level_values(0)

    # Ensure Date index formatting and standardized column names
    df.index = pd.to_datetime(df.index)
    df.index.name = "Date"
    df = df.sort_index()

    # Retain required standard columns
    cols_to_keep = [col for col in ["Open", "High", "Low", "Close", "Volume"] if col in df.columns]
    df = df[cols_to_keep]

    # Save to local raw cache for reproducibility
    df.to_csv(cache_file)
    return df


def fetch_universe_data(
    tickers: Optional[List[str]] = None,
    start_date: str = "2006-01-03",
    end_date: Optional[str] = None,
    auto_adjust: bool = True,
    raw_dir: Union[str, Path] = DEFAULT_RAW_DIR,
    force_reload: bool = False
) -> Dict[str, pd.DataFrame]:
    """
    Download or load raw data for all tickers in the ETF universe.

    Returns
    -------
    Dict[str, pd.DataFrame]
        Dictionary mapping ticker -> DataFrame of OHLCV data.
    """
    if tickers is None:
        univ_config = load_yaml_config("universe.yaml")
        tickers = list(univ_config["universe"]["assets"].keys())

    universe_data = {}
    for ticker in tickers:
        df = fetch_single_etf(
            ticker=ticker,
            start_date=start_date,
            end_date=end_date,
            auto_adjust=auto_adjust,
            raw_dir=raw_dir,
            force_reload=force_reload
        )
        universe_data[ticker] = df

    return universe_data


def get_aligned_dataset(
    universe_data: Dict[str, pd.DataFrame],
    universe_start_date: str = "2006-01-03",
    price_col: str = "Close"
) -> Tuple[pd.DataFrame, Dict[str, pd.Timestamp]]:
    """
    Align multi-asset prices into a single wide DataFrame.
    
    Rules:
    1. Base calendar is built from the union of all trading dates on or after `universe_start_date`.
    2. Before each ETF's inception date, price values are set to `NaN` (uninvestable).
    3. After each ETF's inception date, any transient missing trading day is forward-filled (`ffill`).

    Returns
    -------
    Tuple[pd.DataFrame, Dict[str, pd.Timestamp]]
        - Wide DataFrame of aligned prices (index: Date, columns: tickers)
        - Dictionary mapping ticker -> inception Timestamp
    """
    universe_start = pd.to_datetime(universe_start_date)
    
    # Collect inception dates (first non-null price date per ticker)
    inception_dates = {}
    all_dates = set()

    for ticker, df in universe_data.items():
        sub_df = df[df.index >= universe_start]
        if not sub_df.empty and price_col in sub_df.columns:
            valid_series = sub_df[price_col].dropna()
            if not valid_series.empty:
                inception_dates[ticker] = valid_series.index[0]
                all_dates.update(sub_df.index)

    sorted_dates = pd.DatetimeIndex(sorted(list(all_dates)))
    aligned_prices = pd.DataFrame(index=sorted_dates, columns=list(universe_data.keys()), dtype=float)

    for ticker, df in universe_data.items():
        if ticker in inception_dates:
            inc_date = inception_dates[ticker]
            series = df[price_col].reindex(sorted_dates)
            
            # Post-inception: forward fill missing prices
            post_inc_mask = sorted_dates >= inc_date
            series_post_inc = series[post_inc_mask].ffill()
            
            aligned_prices.loc[post_inc_mask, ticker] = series_post_inc
            # Pre-inception explicitly remains NaN
            aligned_prices.loc[~post_inc_mask, ticker] = np.nan

    aligned_prices.index.name = "Date"
    return aligned_prices, inception_dates


def get_inception_dates(aligned_prices: pd.DataFrame) -> Dict[str, str]:
    """Extract inception date string (YYYY-MM-DD) for each column in aligned prices."""
    inception_dict = {}
    for col in aligned_prices.columns:
        valid = aligned_prices[col].dropna()
        if not valid.empty:
            inception_dict[col] = valid.index[0].strftime("%Y-%m-%d")
        else:
            inception_dict[col] = "N/A"
    return inception_dict


def compute_returns(
    prices: pd.DataFrame,
    method: str = "simple"
) -> pd.DataFrame:
    """
    Compute daily returns for wide price DataFrame.

    Parameters
    ----------
    prices : pd.DataFrame
        DataFrame of asset prices (index: Date, columns: tickers)
    method : str
        'simple' for percentage change, 'log' for log returns

    Returns
    -------
    pd.DataFrame
        Daily return matrix. Inception day and pre-inception days are NaN.
    """
    if method == "simple":
        returns = prices.pct_change(fill_method=None)
    elif method == "log":
        returns = np.log(prices / prices.shift(1))
    else:
        raise ValueError(f"Unsupported return computation method: {method}")

    return returns


if __name__ == "__main__":
    print("Fetching universe data...")
    data_dict = fetch_universe_data(start_date="2006-01-03")
    prices_df, inceptions = get_aligned_dataset(data_dict, universe_start_date="2006-01-03")
    returns_df = compute_returns(prices_df, method="simple")
    
    print("\nSuccessfully processed ETF universe:")
    print(f"Total trading days: {len(prices_df)} (from {prices_df.index[0].date()} to {prices_df.index[-1].date()})")
    print(f"Tickers count: {len(prices_df.columns)}")
    print("\nInception Dates:")
    for ticker, inc_date in get_inception_dates(prices_df).items():
        print(f"  {ticker:6s}: {inc_date}")
