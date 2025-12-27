import numpy as np

def earnings_momentum(financials):
    try:
        eps = financials.loc["Net Income"]
        growth = eps.pct_change(axis=1).mean()
        score = np.tanh(growth * 3)
        return float((score + 1) / 2)
    except Exception:
        return 0.5
