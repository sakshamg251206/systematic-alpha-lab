"""
Data handling module for Systematic Alpha Research Lab.
Includes fetching, caching, date alignment, returns calculation, and provenance tracking.
"""

from .fetcher import (
    fetch_single_etf,
    fetch_universe_data,
    get_aligned_dataset,
    compute_returns,
    get_inception_dates,
    load_yaml_config
)
from .provenance import record_provenance, get_latest_provenance

__all__ = [
    'fetch_single_etf',
    'fetch_universe_data',
    'get_aligned_dataset',
    'compute_returns',
    'get_inception_dates',
    'load_yaml_config',
    'record_provenance',
    'get_latest_provenance'
]
