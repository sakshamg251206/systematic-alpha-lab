import json
import pytest
from pathlib import Path

from systematic_alpha_lab.validation.classifier import classify_signal_verdict, generate_all_verdicts


def test_verdict_survived_classification():
    """Verify strategy meeting all strict thresholds receives SURVIVED verdict."""
    strong_evidence = {
        "net_sharpe": 0.85,
        "net_cagr_pct": 12.5,
        "max_drawdown_pct": -14.2,
        "turnover_ann_pct": 250.0, # 2.5x turnover
        "oos_sharpe": 0.65,
        "cash_cagr_pct": 2.0
    }

    verdict, reasoning = classify_signal_verdict(strong_evidence)
    assert verdict == "SURVIVED"
    assert len(reasoning) == 5


def test_verdict_rejected_classification():
    """Verify strategy with Net Sharpe < 0.4 or Turnover > 10x receives REJECTED verdict."""
    poor_sharpe_evidence = {
        "net_sharpe": 0.15, # < 0.4
        "net_cagr_pct": -2.5,
        "max_drawdown_pct": -35.0,
        "turnover_ann_pct": 400.0,
        "oos_sharpe": 0.05
    }

    verdict, reasoning = classify_signal_verdict(poor_sharpe_evidence)
    assert verdict == "REJECTED"
    assert any("Net Sharpe" in r for r in reasoning)

    high_turnover_evidence = {
        "net_sharpe": 0.6,
        "net_cagr_pct": 8.0,
        "max_drawdown_pct": -15.0,
        "turnover_ann_pct": 1200.0, # 12.0x turnover (> 10x)
        "oos_sharpe": 0.5
    }
    verdict2, reasoning2 = classify_signal_verdict(high_turnover_evidence)
    assert verdict2 == "REJECTED"
    assert any("Annual Turnover" in r for r in reasoning2)


def test_verdict_conditional_classification():
    """Verify strategy with Net Sharpe in [0.4, 0.5) receives CONDITIONAL verdict."""
    marginal_evidence = {
        "net_sharpe": 0.45,
        "net_cagr_pct": 6.0,
        "max_drawdown_pct": -28.0, # > 25% DD
        "turnover_ann_pct": 300.0,
        "oos_sharpe": 0.35,
        "cash_cagr_pct": 2.0
    }

    verdict, reasoning = classify_signal_verdict(marginal_evidence)
    assert verdict == "CONDITIONAL"
    assert len(reasoning) > 0


def test_generate_all_verdicts_file_creation(tmp_path):
    """Verify generate_all_verdicts creates valid verdicts.json file."""
    sample_evidence_map = {
        "Signal1": {
            "net_sharpe": 0.75,
            "net_cagr_pct": 10.0,
            "max_drawdown_pct": -12.0,
            "turnover_ann_pct": 200.0,
            "oos_sharpe": 0.55
        },
        "Signal2": {
            "net_sharpe": 0.2,
            "net_cagr_pct": -1.0,
            "max_drawdown_pct": -40.0,
            "turnover_ann_pct": 1500.0,
            "oos_sharpe": -0.1
        }
    }

    out_map = generate_all_verdicts(sample_evidence_map, output_dir=tmp_path)
    
    assert "Signal1" in out_map
    assert out_map["Signal1"]["verdict"] == "SURVIVED"
    assert out_map["Signal2"]["verdict"] == "REJECTED"

    json_file = tmp_path / "verdicts.json"
    assert json_file.exists()
    with open(json_file, "r") as f:
        data = json.load(f)
    assert data["Signal1"]["verdict"] == "SURVIVED"
