# features/relative_strength.py

import numpy as np
import pandas as pd


def relative_strength_score(
    data: pd.DataFrame,
    lookback_days: int = 126
) -> float:
    """
    Measures relative performance vs benchmark over a medium-term horizon.
    """

    if len(data) < lookback_days:
        return 0.5

    stock_returns = np.log(
        data["Close"] / data["Close"].shift(lookback_days)
    )

    benchmark_returns = np.log(
        data["Benchmark_Close"] / data["Benchmark_Close"].shift(lookback_days)
    )

    rel_perf = stock_returns - benchmark_returns
    rel_perf = rel_perf.dropna()

    if rel_perf.empty:
        return 0.5

    # Normalize using tanh for stability
    score = np.tanh(rel_perf.iloc[-1] * 3)

    # Map to probability space
    return float((score + 1) / 2)
