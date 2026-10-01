"""Command-line interface: ``alpha-lab <command>``."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from . import __version__
from .config import ConfigError, load_config
from .data import DataError, build_provenance, load_universe, read_provenance, verify_provenance, write_provenance
from .paths import get_paths

logger = logging.getLogger("alpha_lab")


def _cmd_run(args: argparse.Namespace) -> int:
    from .pipeline import run_pipeline

    results = run_pipeline(
        verify_data=not args.skip_verify,
        write_web=not args.no_web,
        web_data_dir=Path(args.web_dir) if args.web_dir else None,
    )
    print("\nVerdicts")
    print("-" * 64)
    for s in results.strategies.values():
        m = s.metrics
        print(
            f"  {s.spec.name:<28} {s.verdict.status:<12} "
            f"Sharpe {m.sharpe:5.2f}  CAGR {m.cagr:6.1%}  MaxDD {m.max_drawdown:6.1%}"
        )
    print(f"\nReport: {get_paths().outputs_dir / 'research_report.md'}")
    return 0


def _cmd_fetch(args: argparse.Namespace) -> int:
    paths = get_paths()
    config = load_config(paths.config_dir)
    u = config.universe
    frames = load_universe(u.tickers, paths.raw_data_dir, refresh=True, start=u.data_start, end=u.data_end)
    write_provenance(build_provenance(frames, paths.raw_data_dir, u.source), paths.provenance_file)
    print(f"Downloaded {len(frames)} tickers to {paths.raw_data_dir} and recorded SHA-256 provenance.")
    return 0


def _cmd_verify(args: argparse.Namespace) -> int:
    paths = get_paths()
    config = load_config(paths.config_dir)
    record = read_provenance(paths.provenance_file)
    if record is None:
        raise DataError(f"No provenance record at {paths.provenance_file}")
    verify_provenance(record, paths.raw_data_dir, config.universe.tickers)
    print(f"All {len(config.universe.tickers)} raw data files match their recorded SHA-256 hashes.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="alpha-lab",
        description="Backtest and validate simple trading rules on a 15-ETF universe.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("-v", "--verbose", action="store_true", help="show debug logging")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="run backtests, validation and write all outputs")
    run.add_argument("--no-web", action="store_true", help="do not write website data")
    run.add_argument("--web-dir", help="override the website data output directory")
    run.add_argument("--skip-verify", action="store_true", help="skip the SHA-256 data integrity check")
    run.set_defaults(func=_cmd_run)

    fetch = sub.add_parser("fetch", help="re-download market data from Yahoo Finance")
    fetch.set_defaults(func=_cmd_fetch)

    verify = sub.add_parser("verify", help="check cached data against recorded SHA-256 hashes")
    verify.set_defaults(func=_cmd_verify)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)-7s %(message)s",
        datefmt="%H:%M:%S",
    )
    try:
        return args.func(args)
    except (ConfigError, DataError) as exc:
        logger.error("%s", exc)
        return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
