import numpy as np
import pandas as pd
import pytest

from systematic_alpha_lab.validation.train_test import evaluate_train_test_split


def test_train_test_split_evaluation():
    """Verify Train (2006-2016) vs Test (2017+) split logic and metric metrics."""
    dates = pd.date_range("2006-01-03", "2023-12-31", freq="D")
    np.random.seed(77)

    prices = pd.DataFrame({
        "SPY": 100.0 * np.exp(np.cumsum(np.random.normal(0.0005, 0.01, len(dates))))
    }, index=dates)

    weights = pd.DataFrame({
        "SPY": np.ones(len(dates))
    }, index=dates)

    split_res = evaluate_train_test_split(
        prices=prices,
        weights=weights,
        train_end="2016-12-31",
        test_start="2017-01-01"
    )

    assert "is_sharpe" in split_res
    assert "oos_sharpe" in split_res
    assert "sharpe_decay" in split_res

    # Check date strings
    assert "2006" in split_res["train_period"]
    assert "2016" in split_res["train_period"]
    assert "2017" in split_res["test_period"]
