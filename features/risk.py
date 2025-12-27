import numpy as np

def drawdown_risk(prices):
    rolling_max = prices.cummax()
    drawdown = (prices - rolling_max) / rolling_max
    max_dd = drawdown.min()

    if max_dd < -0.3:
        return 0.8
    elif max_dd < -0.2:
        return 0.6
    else:
        return 0.3
