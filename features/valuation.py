import numpy as np

def valuation_score(info):
    pe = info.get("trailingPE", None)
    if pe is None:
        return 0.5

    if pe < 15:
        return 0.7
    elif pe < 25:
        return 0.55
    else:
        return 0.3
