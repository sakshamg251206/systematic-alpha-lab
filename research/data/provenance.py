import os
import json
import hashlib
import sys
import pandas as pd
import yfinance as yf
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, Optional, Union

from .fetcher import (
    fetch_universe_data,
    get_aligned_dataset,
    get_inception_dates,
    load_yaml_config,
    DEFAULT_CONFIG_DIR,
    DEFAULT_RAW_DIR
)

DEFAULT_METADATA_DIR = Path(__file__).resolve().parent / "metadata"


def calculate_file_hash(file_path: Union[str, Path], algorithm: str = "sha256") -> str:
    """Calculate cryptographic hash of a file."""
    hasher = hashlib.new(algorithm)
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def record_provenance(
    raw_dir: Union[str, Path] = DEFAULT_RAW_DIR,
    metadata_dir: Union[str, Path] = DEFAULT_METADATA_DIR,
    output_filename: str = "provenance.json"
) -> Dict[str, Any]:
    """
    Generate and record data provenance metadata for reproducible research.

    Saves detailed provenance record into JSON file.
    """
    raw_dir = Path(raw_dir)
    metadata_dir = Path(metadata_dir)
    metadata_dir.mkdir(parents=True, exist_ok=True)
    provenance_file = metadata_dir / output_filename

    # Fetch and align dataset
    universe_data = fetch_universe_data(raw_dir=raw_dir, force_reload=False)
    aligned_prices, inception_timestamps = get_aligned_dataset(universe_data, universe_start_date="2006-01-03")

    ticker_metadata = {}
    total_bars = len(aligned_prices)
    
    for ticker, df in universe_data.items():
        cache_file = raw_dir / f"{ticker.upper()}.csv"
        file_hash = calculate_file_hash(cache_file) if cache_file.exists() else None
        
        col_series = aligned_prices[ticker]
        inc_date = get_inception_dates(aligned_prices).get(ticker, "N/A")
        
        # Post inception stats
        post_inc_series = col_series[col_series.index >= pd.to_datetime(inc_date)] if inc_date != "N/A" else col_series
        missing_post_inc = int(post_inc_series.isna().sum())
        valid_post_inc = int(post_inc_series.notna().sum())

        ticker_metadata[ticker] = {
            "inception_date": inc_date,
            "raw_cache_file": f"{ticker.upper()}.csv",
            "sha256_hash": file_hash,
            "total_raw_rows": len(df),
            "first_raw_date": df.index[0].strftime("%Y-%m-%d") if not df.empty else None,
            "last_raw_date": df.index[-1].strftime("%Y-%m-%d") if not df.empty else None,
            "valid_bars_post_inception": valid_post_inc,
            "missing_bars_post_inception": missing_post_inc,
            "missing_ratio_post_inception": round(missing_post_inc / max(valid_post_inc + missing_post_inc, 1), 5)
        }

    provenance_record = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "source": "Yahoo Finance (yfinance API)",
        "universe_name": "15 ETF Systematic Quant Lab",
        "universe_start_date": "2006-01-03",
        "total_universe_trading_days": total_bars,
        "date_range": {
            "start": aligned_prices.index[0].strftime("%Y-%m-%d"),
            "end": aligned_prices.index[-1].strftime("%Y-%m-%d")
        },
        "environment": {
            "python_version": sys.version.split()[0],
            "pandas_version": pd.__version__,
            "yfinance_version": getattr(yf, "__version__", "unknown")
        },
        "tickers_count": len(universe_data),
        "tickers": list(universe_data.keys()),
        "ticker_provenance": ticker_metadata
    }

    with open(provenance_file, "w") as f:
        json.dump(provenance_record, f, indent=2)

    return provenance_record


def get_latest_provenance(metadata_dir: Union[str, Path] = DEFAULT_METADATA_DIR, filename: str = "provenance.json") -> Optional[Dict[str, Any]]:
    """Read latest provenance metadata JSON."""
    prov_path = Path(metadata_dir) / filename
    if not prov_path.exists():
        return None
    with open(prov_path, "r") as f:
        return json.load(f)


if __name__ == "__main__":
    record = record_provenance()
    print("Data provenance recorded successfully:")
    print(f"File saved to: research/data/metadata/provenance.json")
    print(f"Timestamp: {record['timestamp_utc']}")
    print(f"Tickers audited: {record['tickers_count']}")
