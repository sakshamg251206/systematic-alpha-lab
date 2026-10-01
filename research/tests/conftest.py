from __future__ import annotations

import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from systematic_alpha_lab.config import LabConfig, load_config

REAL_CONFIG_DIR = Path(__file__).resolve().parents[1] / "config"


def make_prices(
    n_days: int = 700,
    tickers: tuple[str, ...] = ("AAA", "BBB", "CCC", "DDD"),
    seed: int = 7,
    start: str = "2015-01-01",
) -> pd.DataFrame:
    """Geometric random walks on a business-day calendar."""
    rng = np.random.default_rng(seed)
    index = pd.bdate_range(start, periods=n_days)
    drifts = np.linspace(-0.0004, 0.0008, len(tickers))
    vols = np.linspace(0.006, 0.02, len(tickers))
    data = {
        t: 100.0 * np.exp(np.cumsum(rng.normal(mu, sigma, n_days)))
        for t, mu, sigma in zip(tickers, drifts, vols, strict=True)
    }
    return pd.DataFrame(data, index=index)


@pytest.fixture
def price_factory():
    return make_prices


@pytest.fixture
def prices() -> pd.DataFrame:
    return make_prices()


@pytest.fixture
def real_config() -> LabConfig:
    return load_config(REAL_CONFIG_DIR)


@pytest.fixture
def synthetic_home(tmp_path: Path) -> Path:
    """A self-contained research directory with the real config and synthetic
    prices for every configured ticker (enough history for warm-up)."""
    home = tmp_path / "research"
    shutil.copytree(REAL_CONFIG_DIR, home / "config")
    config = load_config(home / "config")
    raw_dir = home / "data" / "raw"
    raw_dir.mkdir(parents=True)

    tickers = tuple(config.universe.tickers)
    prices = make_prices(n_days=520 * 12, tickers=tickers, seed=11, start="2005-06-01")
    # Cash ETFs: very low volatility, small positive drift.
    for t in config.universe.cash_tickers:
        prices[t] = 100.0 * np.exp(np.cumsum(np.full(len(prices), 0.00008)))
    # One ETF launches late to exercise the inception logic.
    prices.loc[prices.index < "2007-04-11", "HYG"] = np.nan

    for t in tickers:
        col = prices[t].dropna()
        frame = pd.DataFrame({"Open": col, "High": col, "Low": col, "Close": col, "Volume": 1_000})
        frame.index.name = "Date"
        frame.to_csv(raw_dir / f"{t}.csv")
    return home
