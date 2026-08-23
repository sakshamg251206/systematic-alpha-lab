import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Union, Optional


def calculate_transaction_costs(turnover: pd.Series, bps: float = 10.0) -> pd.Series:
    """
    Compute daily dollar transaction cost fraction given daily turnover and bps fee.

    Parameters
    ----------
    turnover : pd.Series
        Daily portfolio turnover series (sum of absolute weight changes).
    bps : float
        Transaction cost in basis points (1 bps = 0.0001 = 0.01%).

    Returns
    -------
    pd.Series
        Daily transaction cost deduction as a decimal fraction.
    """
    cost_factor = bps / 10000.0
    return turnover * cost_factor


def calculate_net_returns(
    gross_returns: pd.Series,
    turnover: pd.Series,
    bps: float = 10.0
) -> Tuple[pd.Series, pd.Series]:
    """
    Subtract transaction costs from gross returns.

    Returns
    -------
    Tuple[pd.Series, pd.Series]
        - net_returns: Gross returns minus transaction costs.
        - transaction_costs: Transaction cost series.
    """
    costs = calculate_transaction_costs(turnover, bps=bps)
    net_returns = gross_returns - costs
    return net_returns, costs


class TransactionCostModel:
    """Transaction cost manager supporting 1, 5, 10, 25 bps cost assumptions."""

    def __init__(self, default_bps: float = 10.0):
        self.default_bps = default_bps

    def apply_costs(
        self,
        gross_returns: pd.Series,
        turnover: pd.Series,
        bps: Optional[float] = None
    ) -> Tuple[pd.Series, pd.Series]:
        cost_bps = bps if bps is not None else self.default_bps
        return calculate_net_returns(gross_returns, turnover, bps=cost_bps)

    def evaluate_cost_sensitivity(
        self,
        gross_returns: pd.Series,
        turnover: pd.Series,
        bps_list: List[float] = [1.0, 5.0, 10.0, 25.0]
    ) -> Dict[float, pd.Series]:
        """Evaluate net returns across multiple cost scenarios (1, 5, 10, 25 bps)."""
        sensitivity_results = {}
        for bps in bps_list:
            net_ret, _ = calculate_net_returns(gross_returns, turnover, bps=bps)
            sensitivity_results[bps] = net_ret
        return sensitivity_results
