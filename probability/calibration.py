# probability/calibration.py

import numpy as np


def calibrate_probability(
    raw_prob: float,
    floor: float = 0.35,
    ceiling: float = 0.75
) -> float:
    """
    Calibrates raw probabilities into a realistic institutional range.

    No serious long-horizon system should output 90%+ confidence.
    """

    if raw_prob < 0 or raw_prob > 1:
        raise ValueError("Probability must be between 0 and 1")

    calibrated = floor + raw_prob * (ceiling - floor)

    return round(float(calibrated), 3)


def calibrate_probabilities(prob_dict: dict) -> dict:
    """
    Apply calibration across all probabilities.
    """
    return {
        k: calibrate_probability(v)
        for k, v in prob_dict.items()
    }
