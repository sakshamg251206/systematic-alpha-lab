"""Rule-based verdicts. Every strategy is classified by the same thresholds
(``validation.yaml``); nothing is hand-assigned.

* REJECTED    - any hard failure: Sharpe below the reject floor, excessive
                turnover, or out-of-sample Sharpe below its floor.
* SURVIVED    - passes every survival test.
* CONDITIONAL - not rejected, but fails at least one survival test.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal

from ..config import VerdictThresholds

Status = Literal["SURVIVED", "CONDITIONAL", "REJECTED"]


@dataclass(frozen=True)
class Check:
    id: str
    label: str
    value: float
    threshold: float
    comparator: Literal[">=", ">", "<", "<="]
    passed: bool
    unit: Literal["ratio", "percent", "multiple"]

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class Verdict:
    status: Status
    reasons: list[str]
    checks: list[Check]  # the five survival tests


def _fmt(value: float, unit: str) -> str:
    if unit == "percent":
        return f"{value:.1%}"
    if unit == "multiple":
        return f"{value:.1f}x"
    return f"{value:.2f}"


def _check(id_: str, label: str, value: float, comparator: str, threshold: float, unit: str) -> Check:
    ops = {">=": value >= threshold, ">": value > threshold, "<": value < threshold, "<=": value <= threshold}
    return Check(id_, label, value, threshold, comparator, bool(ops[comparator]), unit)  # type: ignore[arg-type]


def classify(
    sharpe: float,
    cagr: float,
    max_drawdown: float,
    turnover: float,
    oos_sharpe: float,
    t: VerdictThresholds,
    oos_label: str = "Out-of-sample Sharpe",
) -> Verdict:
    """Classify a strategy from its full-period net metrics and OOS Sharpe.

    ``max_drawdown`` may be passed as a negative number; its magnitude is used.
    """
    dd = abs(max_drawdown)
    checks = [
        _check("sharpe", "Sharpe ratio after costs", sharpe, ">=", t.survive_min_sharpe, "ratio"),
        _check("cagr", "Annual return beats cash", cagr, ">", t.survive_min_cagr, "percent"),
        _check("drawdown", "Worst loss from peak", dd, "<", t.survive_max_drawdown, "percent"),
        _check("turnover", "Trading per year", turnover, "<", t.survive_max_turnover, "multiple"),
        _check("oos_sharpe", oos_label, oos_sharpe, ">=", t.survive_min_oos_sharpe, "ratio"),
    ]

    rejections = []
    if sharpe < t.reject_min_sharpe:
        rejections.append(f"Sharpe ratio {sharpe:.2f} is below the {t.reject_min_sharpe:.2f} rejection floor")
    if turnover > t.reject_max_turnover:
        rejections.append(f"Turnover of {turnover:.1f}x per year exceeds the {t.reject_max_turnover:.0f}x limit")
    if oos_sharpe < t.reject_min_oos_sharpe:
        rejections.append(
            f"Out-of-sample Sharpe {oos_sharpe:.2f} is below the {t.reject_min_oos_sharpe:.2f} rejection floor"
        )
    if rejections:
        return Verdict("REJECTED", rejections, checks)

    failed = [c for c in checks if not c.passed]
    if not failed:
        return Verdict("SURVIVED", ["Passes all five survival tests"], checks)

    reasons = [f"{c.label}: {_fmt(c.value, c.unit)} (needs {c.comparator} {_fmt(c.threshold, c.unit)})" for c in failed]
    return Verdict("CONDITIONAL", reasons, checks)
