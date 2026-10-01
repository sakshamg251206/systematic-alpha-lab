"""SHA-256 provenance for the cached raw data.

``alpha-lab fetch`` records a hash of every raw CSV. Every subsequent pipeline
run verifies the cache against that record, so published results can always
be traced back to the exact bytes they were computed from.
"""

from __future__ import annotations

import hashlib
import json
import platform
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from .loader import DataError, cache_path


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_provenance(frames: dict[str, pd.DataFrame], raw_dir: Path, source: str) -> dict[str, Any]:
    try:
        import yfinance as yf

        yf_version = getattr(yf, "__version__", "unknown")
    except ImportError:  # pragma: no cover
        yf_version = "not installed"

    tickers = {}
    for ticker, df in frames.items():
        tickers[ticker] = {
            "file": cache_path(raw_dir, ticker).name,
            "sha256": file_sha256(cache_path(raw_dir, ticker)),
            "rows": len(df),
            "first_date": df.index[0].strftime("%Y-%m-%d"),
            "last_date": df.index[-1].strftime("%Y-%m-%d"),
        }
    return {
        "retrieved_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "source": source,
        "environment": {
            "python": platform.python_version(),
            "pandas": pd.__version__,
            "yfinance": yf_version,
        },
        "tickers": tickers,
    }


def write_provenance(record: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def read_provenance(path: Path) -> dict[str, Any] | None:
    if not Path(path).exists():
        return None
    return json.loads(Path(path).read_text(encoding="utf-8"))


def verify_provenance(record: dict[str, Any], raw_dir: Path, tickers: list[str]) -> None:
    """Raise :class:`DataError` if any cached file differs from its recorded hash."""
    recorded = record.get("tickers", {})
    problems = []
    for ticker in tickers:
        entry = recorded.get(ticker)
        if entry is None:
            problems.append(f"{ticker}: not in provenance record")
            continue
        path = cache_path(raw_dir, ticker)
        if not path.exists():
            problems.append(f"{ticker}: cache file missing")
        elif file_sha256(path) != entry["sha256"]:
            problems.append(f"{ticker}: SHA-256 mismatch (file changed since it was recorded)")
    if problems:
        raise DataError(
            "Raw data does not match data/metadata/provenance.json:\n  "
            + "\n  ".join(problems)
            + "\nRun `alpha-lab fetch` to re-download and re-record the dataset."
        )
