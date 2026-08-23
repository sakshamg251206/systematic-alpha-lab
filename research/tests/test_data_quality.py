import json
import numpy as np
import pandas as pd
import pytest
from pathlib import Path

from research.data.fetcher import (
    fetch_universe_data,
    get_aligned_dataset,
    get_inception_dates,
    load_yaml_config
)
from research.data.provenance import (
    record_provenance,
    get_latest_provenance,
    DEFAULT_METADATA_DIR,
    DEFAULT_RAW_DIR
)

EXPECTED_15_ETFS = [
    "SPY", "QQQ", "IWM", "EFA", "EEM",
    "SHY", "IEF", "TLT", "TIP", "LQD",
    "HYG", "DBC", "GLD", "BIL", "SHV"
]


@pytest.fixture(scope="module")
def dataset():
    """Load cached raw data and aligned prices fixture."""
    univ_data = fetch_universe_data(raw_dir=DEFAULT_RAW_DIR, force_reload=False)
    aligned_prices, inceptions = get_aligned_dataset(univ_data, universe_start_date="2006-01-03")
    return univ_data, aligned_prices, inceptions


def test_universe_etf_completeness(dataset):
    """Verify all 15 required ETFs are present in universe."""
    _, aligned_prices, _ = dataset
    present_tickers = list(aligned_prices.columns)
    
    for expected_ticker in EXPECTED_15_ETFS:
        assert expected_ticker in present_tickers, f"Ticker {expected_ticker} missing from aligned dataset."
    assert len(present_tickers) == 15


def test_universe_start_date(dataset):
    """Verify aligned dataset start date matches 2006-01-03."""
    _, aligned_prices, _ = dataset
    first_date_str = aligned_prices.index[0].strftime("%Y-%m-%d")
    assert first_date_str == "2006-01-03", f"Expected dataset start date 2006-01-03, got {first_date_str}"


def test_no_zero_or_negative_prices(dataset):
    """Ensure all prices post-inception are strictly positive and finite."""
    _, aligned_prices, _ = dataset
    
    for col in aligned_prices.columns:
        valid_prices = aligned_prices[col].dropna()
        assert (valid_prices > 0).all(), f"Found non-positive price in ticker {col}"
        assert not np.isinf(valid_prices).any(), f"Found inf price in ticker {col}"


def test_inception_dates_handling(dataset):
    """Verify pre-inception prices are NaN and post-inception prices are valid."""
    _, aligned_prices, inceptions = dataset

    # HYG launched in April 2007 -> must be NaN on 2006-01-03
    assert np.isnan(aligned_prices.loc["2006-01-03", "HYG"])
    assert "HYG" in inceptions
    hyg_inc_date = inceptions["HYG"].strftime("%Y-%m-%d")
    assert hyg_inc_date.startswith("2007-04"), f"Unexpected inception date for HYG: {hyg_inc_date}"

    # BIL launched in May 2007 -> must be NaN on 2006-01-03
    assert np.isnan(aligned_prices.loc["2006-01-03", "BIL"])
    
    # SPY was active on 2006-01-03 -> must NOT be NaN
    assert not np.isnan(aligned_prices.loc["2006-01-03", "SPY"])


def test_post_inception_missing_ratio(dataset):
    """Verify post-inception missing data ratio is below maximum threshold in validation config."""
    _, aligned_prices, inceptions = dataset
    val_config = load_yaml_config("validation.yaml")
    max_allowed = val_config["validation"]["data_quality"]["max_missing_post_inception_pct"]

    for col in aligned_prices.columns:
        inc_date = inceptions[col]
        post_inc_series = aligned_prices.loc[aligned_prices.index >= inc_date, col]
        missing_count = post_inc_series.isna().sum()
        total_count = len(post_inc_series)
        missing_ratio = missing_count / total_count
        
        assert missing_ratio <= max_allowed, (
            f"Ticker {col} exceeded missing threshold post-inception: "
            f"{missing_ratio:.4f} > {max_allowed}"
        )


def test_provenance_json_integrity():
    """Verify provenance JSON exists, contains required metadata and SHA256 hashes for all 15 raw CSVs."""
    record = get_latest_provenance(metadata_dir=DEFAULT_METADATA_DIR)
    if record is None:
        record = record_provenance(metadata_dir=DEFAULT_METADATA_DIR)

    assert record is not None
    assert record["universe_start_date"] == "2006-01-03"
    assert record["tickers_count"] == 15
    assert len(record["ticker_provenance"]) == 15

    for ticker in EXPECTED_15_ETFS:
        assert ticker in record["ticker_provenance"]
        ticker_meta = record["ticker_provenance"][ticker]
        assert ticker_meta["sha256_hash"] is not None
        assert len(ticker_meta["sha256_hash"]) == 64  # SHA256 hex string length
        assert ticker_meta["valid_bars_post_inception"] > 4000
