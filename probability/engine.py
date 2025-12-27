from config.settings import WEIGHTS

def compute_probabilities(scores):
    p_outperform = sum(scores[k] * WEIGHTS[k] for k in scores)
    p_positive = min(0.95, p_outperform + 0.1)
    p_drawdown = scores["risk"]

    return {
        "outperformance": round(p_outperform, 3),
        "positive_return": round(p_positive, 3),
        "drawdown_risk": round(p_drawdown, 3)
    }
