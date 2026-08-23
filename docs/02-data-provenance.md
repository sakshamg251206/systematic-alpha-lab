# Data Provenance & Lineage Protocol

## Data Source & Caching
- **Primary Source**: Yahoo Finance API via `yfinance`.
- **Adjustment Mode**: `auto_adjust=True` (dividend and stock-split adjusted close prices).
- **Raw Cache Location**: `research/data/raw/{TICKER}.csv`.
- **Reproducibility Guarantee**: Raw CSV files are immutable after download. Every raw CSV file is hashed using **SHA256** and recorded into `research/data/metadata/provenance.json`.

---

## Calendar Alignment & Inception Rules

- **Universe Start Date**: `2006-01-03`
- **Master Trading Calendar**: Derived from trading days of benchmark `SPY`.
- **Asset Inception Protocol**:
  - Assets active prior to 2006 (e.g. `SPY`, `QQQ`, `TLT`) start on `2006-01-03`.
  - Assets launched after 2006 enter dynamically on their first valid trading date:
    - `DBC`: 2006-02-06
    - `SHV`: 2007-01-11
    - `HYG`: 2007-04-11
    - `BIL`: 2007-05-30
  - **Pre-Inception Rule**: All dates prior to an asset's inception date MUST remain `NaN` (uninvestable). Pre-inception assets receive **0.0 position weight**.
