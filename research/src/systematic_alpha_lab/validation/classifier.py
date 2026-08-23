import json
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, Any, Union, List, Tuple

DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parent.parent.parent.parent / "outputs" / "validation"


def classify_signal_verdict(evidence: Dict[str, Any]) -> Tuple[str, List[str]]:
    """
    Classifies signal verdict programmatically based on quantitative evidence thresholds.

    Rules:
    - ✅ Survived: Net Sharpe >= 0.5 AND Net CAGR > Cash (2.0%) AND Max DD < 25% AND Turnover < 8x AND OOS Sharpe >= 0.3
    - ❌ Rejected: Net Sharpe < 0.4 OR Turnover > 10x OR OOS Sharpe < 0.2
    - ⚠️ Conditional: Net Sharpe between 0.4 and 0.5 OR works only in specific regimes

    Parameters
    ----------
    evidence : Dict[str, Any]
        Dictionary of strategy performance metrics containing:
        net_sharpe, net_cagr_pct, max_drawdown_pct, turnover_ann_pct, oos_sharpe, cash_cagr_pct.

    Returns
    -------
    Tuple[str, List[str]]
        - verdict: 'SURVIVED', 'CONDITIONAL', or 'REJECTED'
        - reasoning: List of evidence strings explaining the classification.
    """
    net_sharpe = evidence.get("net_sharpe", 0.0)
    net_cagr = evidence.get("net_cagr_pct", 0.0)
    max_dd_pct = abs(evidence.get("max_drawdown_pct", 0.0))
    turnover = evidence.get("turnover_ann_pct", 0.0) / 100.0  # Turnover multiple e.g. 4.5x
    oos_sharpe = evidence.get("oos_sharpe", 0.0)
    cash_cagr = evidence.get("cash_cagr_pct", 2.0)

    reasoning = []

    # Check Rejection criteria
    rejection_reasons = []
    if net_sharpe < 0.4:
        rejection_reasons.append(f"Net Sharpe ({net_sharpe:.3f}) < 0.4 threshold")
    if turnover > 10.0:
        rejection_reasons.append(f"Annual Turnover ({turnover:.1f}x) > 10x leverage limit")
    if oos_sharpe < 0.2:
        rejection_reasons.append(f"Out-of-Sample Sharpe ({oos_sharpe:.3f}) < 0.2 threshold")

    if rejection_reasons:
        return "REJECTED", rejection_reasons

    # Check Survived criteria
    survival_checks = [
        (net_sharpe >= 0.5, f"Net Sharpe ({net_sharpe:.3f}) >= 0.5"),
        (net_cagr > cash_cagr, f"Net CAGR ({net_cagr:.2f}%) > Cash Benchmark ({cash_cagr:.2f}%)"),
        (max_dd_pct < 25.0, f"Max Drawdown ({max_dd_pct:.2f}%) < 25.0%"),
        (turnover < 8.0, f"Turnover ({turnover:.1f}x) < 8.0x"),
        (oos_sharpe >= 0.3, f"OOS Sharpe ({oos_sharpe:.3f}) >= 0.3")
    ]

    all_survived = all(check[0] for check in survival_checks)

    if all_survived:
        reasoning = [check[1] for check in survival_checks]
        return "SURVIVED", reasoning

    # Otherwise Conditional
    conditional_reasons = []
    if 0.4 <= net_sharpe < 0.5:
        conditional_reasons.append(f"Net Sharpe ({net_sharpe:.3f}) is in conditional range [0.4, 0.5)")
    if max_dd_pct >= 25.0:
        conditional_reasons.append(f"Max Drawdown ({max_dd_pct:.2f}%) exceeds 25% threshold")
    if turnover >= 8.0:
        conditional_reasons.append(f"Turnover ({turnover:.1f}x) in high range [8.0x, 10.0x]")
    if oos_sharpe < 0.3:
        conditional_reasons.append(f"OOS Sharpe ({oos_sharpe:.3f}) in conditional range [0.2, 0.3)")

    if not conditional_reasons:
        conditional_reasons.append("Strategy performs conditionally across selected market regimes")

    return "CONDITIONAL", conditional_reasons


def generate_all_verdicts(
    evidence_dict: Dict[str, Dict[str, Any]],
    output_dir: Union[str, Path] = DEFAULT_OUTPUT_DIR
) -> Dict[str, Any]:
    """
    Generate programmatic verdicts for all signals and save verdicts.json.

    Parameters
    ----------
    evidence_dict : Dict[str, Dict[str, Any]]
        Mapping signal_name -> evidence metrics dict.
    output_dir : Union[str, Path]
        Output directory path.

    Returns
    -------
    Dict[str, Any]
        JSON-serializable verdicts map.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    verdicts_output = {}
    for sig_name, evidence in evidence_dict.items():
        verdict, reasoning = classify_signal_verdict(evidence)
        verdicts_output[sig_name] = {
            "verdict": verdict,
            "evidence": evidence,
            "reasoning": reasoning
        }

    out_file = output_dir / "verdicts.json"
    with open(out_file, "w") as f:
        json.dump(verdicts_output, f, indent=2)

    return verdicts_output
