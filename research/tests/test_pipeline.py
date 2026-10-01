"""End-to-end run on synthetic data in an isolated research directory."""

import json

import pytest

from systematic_alpha_lab.cli import main
from systematic_alpha_lab.config import load_config
from systematic_alpha_lab.data import build_provenance, load_universe, write_provenance
from systematic_alpha_lab.paths import get_paths
from systematic_alpha_lab.pipeline import run_pipeline
from systematic_alpha_lab.reporting import SCHEMA_VERSION
from systematic_alpha_lab.signals import STRATEGIES


@pytest.fixture
def lab_home(synthetic_home, monkeypatch):
    monkeypatch.setenv("ALPHA_LAB_HOME", str(synthetic_home))
    paths = get_paths()
    config = load_config(paths.config_dir)
    frames = load_universe(config.universe.tickers, paths.raw_data_dir)
    write_provenance(build_provenance(frames, paths.raw_data_dir, "synthetic"), paths.provenance_file)
    return paths


def test_pipeline_writes_complete_outputs(lab_home, tmp_path):
    web_dir = tmp_path / "web"
    results = run_pipeline(lab_home, web_data_dir=web_dir)

    assert set(results.strategies) == set(STRATEGIES)
    for s in results.strategies.values():
        assert s.verdict.status in {"SURVIVED", "CONDITIONAL", "REJECTED"}
        # Every portfolio is evaluated on the same window.
        assert s.backtest.nav.index[0] == results.evaluation_index[0]

    assert (lab_home.outputs_dir / "research_report.md").read_text().startswith("# Systematic Alpha Lab")
    assert (lab_home.outputs_dir / "summary_metrics.csv").exists()

    payload = json.loads((web_dir / "lab-results.json").read_text())
    assert payload["schema_version"] == SCHEMA_VERSION
    assert len(payload["strategies"]) == len(STRATEGIES)
    assert len(payload["benchmarks"]) == 3
    n = len(payload["dates"])
    for item in payload["strategies"] + payload["benchmarks"]:
        assert len(item["series"]["nav"]) == n
        assert len(item["series"]["drawdown"]) == n
    assert payload["dates"][-1] == payload["meta"]["evaluation_end"]
    assert {u["ticker"] for u in payload["universe"]} == set(load_config(lab_home.config_dir).universe.tickers)
    assert payload["robustness"]


def test_pipeline_output_is_deterministic(lab_home, tmp_path):
    run_pipeline(lab_home, web_data_dir=tmp_path / "a")
    run_pipeline(lab_home, web_data_dir=tmp_path / "b")
    a = (tmp_path / "a" / "lab-results.json").read_text()
    b = (tmp_path / "b" / "lab-results.json").read_text()
    assert a == b


def test_cli_run_and_verify(lab_home, tmp_path, capsys):
    assert main(["verify"]) == 0
    assert main(["run", "--web-dir", str(tmp_path / "w")]) == 0
    assert "Verdicts" in capsys.readouterr().out


def test_cli_reports_corrupted_data(lab_home):
    with (lab_home.raw_data_dir / "QQQ.csv").open("a") as fh:
        fh.write("2099-01-01,1,1,1,1,1\n")
    assert main(["run", "--no-web"]) == 2
