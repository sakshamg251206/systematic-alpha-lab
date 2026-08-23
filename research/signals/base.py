from abc import ABC, abstractmethod
import pandas as pd
from typing import Dict, Any


class BaseSignal(ABC):
    """Abstract Base Class for quantitative trading signals."""

    def __init__(self, name: str, params: Dict[str, Any]):
        self.name = name
        self.params = params

    @abstractmethod
    def generate_signals(self, prices: pd.DataFrame) -> pd.DataFrame:
        """
        Generate raw position signals given aligned price series.

        Parameters
        ----------
        prices : pd.DataFrame
            Aligned price DataFrame (dates x tickers)

        Returns
        -------
        pd.DataFrame
            Signal matrix (dates x tickers), values typically in [-1.0, +1.0].
            Pre-inception dates MUST remain NaN.
        """
        pass
