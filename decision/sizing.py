def position_size(capital, drawdown_risk):
    base = 0.25
    adjusted = base * (1 - drawdown_risk)
    return round(capital * adjusted, 2)
