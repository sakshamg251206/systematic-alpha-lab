import json

import numpy as np
import pandas as pd
import pytest

from systematic_alpha_lab.config import ConfigError, load_config
from systematic_alpha_lab.data import (
    DataError,
    align_prices,
    build_provenance,
    check_price_quality,
    compute_returns,
    load_universe,
    verify_provenance,
)


def _frame(dates, closes):
    return pd.DataFrame({"Close": closes}, index=pd.DatetimeIndex(dates, name="Date"))


def test_align_keeps_pre_inception_nan_and_forward_fills_gaps():
    frames = {
        "OLD": _frame(["2020-01-01", "2020-01-02", "2020-01-03", "2020-01-06"], [1.0, 2.0, 3.0, 4.0]),
        "NEW": _frame(["2020-01-03", "2020-01-06"], [10.0, 11.0]),
        "GAP": _frame(["2020-01-01", "2020-01-03", "2020-01-06"], [5.0, 6.0, 7.0]),
    }
    prices = align_prices(frames, start="2020-01-01")
    assert prices["NEW"].isna().tolist() == [True, True, False, False]
    assert prices.loc["2020-01-02", "GAP"] == 5.0  # forward-filled after inception
    assert list(prices.index) == list(pd.to_datetime(["2020-01-01", "2020-01-02", "2020-01-03", "2020-01-06"]))


def test_align_respects_start_and_end():
    frames = {"A": _frame(pd.bdate_range("2020-01-01", periods=10), np.arange(1.0, 11.0))}
    prices = align_prices(frames, start="2020-01-03", end="2020-01-08")
    assert prices.index[0] == pd.Timestamp("2020-01-03")
    assert prices.index[-1] == pd.Timestamp("2020-01-08")


def test_align_rejects_missing_price_field():
    with pytest.raises(DataError):
        align_prices({"A": pd.DataFrame({"Open": [1.0]}, index=pd.DatetimeIndex(["2020-01-01"]))}, "2020-01-01")


def test_returns_methods():
    prices = pd.DataFrame({"A": [100.0, 110.0, 99.0]})
    simple = compute_returns(prices)
    assert np.isnan(simple.iloc[0, 0])
    assert simple.iloc[1, 0] == pytest.approx(0.10)
    assert compute_returns(prices, "log").iloc[2, 0] == pytest.approx(np.log(0.9))
    with pytest.raises(ValueError):
        compute_returns(prices, "weird")


def test_quality_check_rejects_non_positive_prices():
    prices = pd.DataFrame({"A": [1.0, 0.0, 1.0]}, index=pd.bdate_range("2020-01-01", periods=3))
    with pytest.raises(DataError, match="Non-positive"):
        check_price_quality(prices)


def test_quality_check_flags_jumps_as_warnings():
    prices = pd.DataFrame({"A": [1.0, 2.0, 2.0]}, index=pd.bdate_range("2020-01-01", periods=3))
    warnings = check_price_quality(prices, max_abs_daily_return=0.5)
    assert len(warnings) == 1 and "A" in warnings[0]


def test_quality_check_rejects_unsorted_index():
    prices = pd.DataFrame({"A": [1.0, 1.0]}, index=pd.DatetimeIndex(["2020-01-02", "2020-01-01"]))
    with pytest.raises(DataError):
        check_price_quality(prices)


def test_load_universe_reports_missing_cache_without_network(tmp_path, monkeypatch):
    import systematic_alpha_lab.data.loader as loader

    def offline(*args, **kwargs):
        raise DataError("offline")

    monkeypatch.setattr(loader, "download_ticker", offline)
    with pytest.raises(DataError):
        load_universe(["ZZZ"], tmp_path)


def test_provenance_detects_tampering(synthetic_home):
    raw = synthetic_home / "data" / "raw"
    config = load_config(synthetic_home / "config")
    frames = load_universe(config.universe.tickers, raw)
    record = json.loads(json.dumps(build_provenance(frames, raw, "synthetic")))
    verify_provenance(record, raw, config.universe.tickers)  # clean

    with (raw / "SPY.csv").open("a") as fh:
        fh.write("2099-01-01,1,1,1,1,1\n")
    with pytest.raises(DataError, match="SPY: SHA-256 mismatch"):
        verify_provenance(record, raw, config.universe.tickers)


def test_real_config_is_consistent(real_config):
    u = real_config.universe
    assert len(u.tickers) == 15
    assert set(u.cash_tickers) == {"BIL", "SHV"}
    assert set(real_config.backtest.cash_preference) <= set(u.cash_tickers)
    assert real_config.backtest.total_cost_bps == 15.0


def test_invalid_config_is_rejected(synthetic_home):
    path = synthetic_home / "config" / "backtest.yaml"
    path.write_text(path.read_text().replace("execution_lag_days: 1", "execution_lag_days: 0"))
    with pytest.raises(ConfigError, match="look-ahead"):
        load_config(synthetic_home / "config")


def test_missing_config_file_is_reported(tmp_path):
    with pytest.raises(ConfigError, match="not found"):
        load_config(tmp_path)
