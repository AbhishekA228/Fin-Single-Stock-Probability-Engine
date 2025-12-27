def guidance(prob):
    if prob["outperformance"] > 0.65 and prob["drawdown_risk"] < 0.25:
        return "ENTER / ADD"
    if prob["outperformance"] > 0.55:
        return "HOLD"
    if prob["drawdown_risk"] > 0.25:
        return "REDUCE / EXIT"
    return "AVOID"
