"""
Probability calibration module
Ensures probabilities stay within realistic institutional ranges
"""

import logging
from typing import Dict, Optional
import numpy as np
from config.settings import settings
from core.exceptions import ProbabilityComputationError

logger = logging.getLogger(__name__)


def calibrate_probability(
    raw_prob: float,
    floor: Optional[float] = None,
    ceiling: Optional[float] = None
) -> float:
    """
    Calibrate raw probability into institutional range.
    
    No serious long-horizon system should output extreme confidence (90%+).
    This constrains probabilities to realistic bounds.
    
    Args:
        raw_prob: Raw probability from [0, 1]
        floor: Minimum probability (default from settings)
        ceiling: Maximum probability (default from settings)
        
    Returns:
        Calibrated probability in [floor, ceiling]
        
    Raises:
        ProbabilityComputationError: If inputs invalid
    """
    try:
        # Use settings defaults if not provided
        if floor is None:
            floor = settings.CONFIDENCE_FLOOR
        if ceiling is None:
            ceiling = settings.CONFIDENCE_CEILING
        
        # Validate inputs
        if not (0 <= raw_prob <= 1):
            raise ProbabilityComputationError(
                f"Raw probability must be in [0, 1], got {raw_prob}",
                details={"raw_prob": raw_prob}
            )
        
        if not (0 <= floor <= 1):
            raise ProbabilityComputationError(
                f"Floor must be in [0, 1], got {floor}",
                details={"floor": floor}
            )
        
        if not (0 <= ceiling <= 1):
            raise ProbabilityComputationError(
                f"Ceiling must be in [0, 1], got {ceiling}",
                details={"ceiling": ceiling}
            )
        
        if floor >= ceiling:
            raise ProbabilityComputationError(
                f"Floor must be less than ceiling, got {floor} >= {ceiling}",
                details={"floor": floor, "ceiling": ceiling}
            )
        
        # Calibrate: linearly map [0, 1] to [floor, ceiling]
        calibrated = floor + raw_prob * (ceiling - floor)
        
        logger.debug(
            f"Calibrated probability: raw={raw_prob:.4f}, "
            f"floor={floor:.4f}, ceiling={ceiling:.4f}, "
            f"calibrated={calibrated:.4f}"
        )
        
        return round(float(calibrated), 3)
        
    except ProbabilityComputationError:
        raise
    except Exception as e:
        logger.error(f"Error calibrating probability: {str(e)}")
        raise ProbabilityComputationError(
            f"Failed to calibrate probability: {str(e)}",
            details={"error_type": type(e).__name__}
        )


def calibrate_probabilities(
    prob_dict: Dict[str, float],
    floor: Optional[float] = None,
    ceiling: Optional[float] = None
) -> Dict[str, float]:
    """
    Apply calibration across all probabilities in a dictionary.
    
    Args:
        prob_dict: Dictionary of probabilities
        floor: Minimum probability (default from settings)
        ceiling: Maximum probability (default from settings)
        
    Returns:
        Dictionary with calibrated probabilities
        
    Raises:
        ProbabilityComputationError: If calibration fails
    """
    try:
        if not prob_dict:
            raise ProbabilityComputationError(
                "Empty probability dictionary",
                details={"reason": "No probabilities to calibrate"}
            )
        
        logger.info(f"Calibrating {len(prob_dict)} probabilities")
        
        calibrated = {}
        for key, value in prob_dict.items():
            try:
                calibrated[key] = calibrate_probability(value, floor, ceiling)
            except ProbabilityComputationError as e:
                logger.error(f"Failed to calibrate {key}: {e}")
                raise
        
        logger.info(f"Successfully calibrated probabilities: {calibrated}")
        return calibrated
        
    except ProbabilityComputationError:
        raise
    except Exception as e:
        logger.error(f"Error calibrating probabilities: {str(e)}")
        raise ProbabilityComputationError(
            f"Failed to calibrate probabilities: {str(e)}",
            details={"error_type": type(e).__name__}
        )


def adaptive_calibration(
    raw_probs: Dict[str, float],
    confidence_level: float,
    floor: Optional[float] = None,
    ceiling: Optional[float] = None
) -> Dict[str, float]:
    """
    Apply adaptive calibration based on confidence level.
    
    When confidence is low, probabilities are tightened towards 0.5 (neutral).
    When confidence is high, probabilities maintain more variation.
    
    Args:
        raw_probs: Raw probabilities
        confidence_level: Confidence level [0, 1]
        floor: Minimum calibration floor
        ceiling: Maximum calibration ceiling
        
    Returns:
        Adaptively calibrated probabilities
    """
    try:
        if not (0 <= confidence_level <= 1):
            raise ProbabilityComputationError(
                f"Confidence level must be in [0, 1], got {confidence_level}"
            )
        
        # Adjust range based on confidence
        # Low confidence: narrow range around 0.5
        # High confidence: wider range per settings
        
        base_floor = floor or settings.CONFIDENCE_FLOOR
        base_ceiling = ceiling or settings.CONFIDENCE_CEILING
        
        # Shrink the range proportionally to (1 - confidence)
        neutral = 0.5
        confidence_factor = 0.3 + 0.7 * confidence_level  # Range [0.3, 1.0]
        
        adaptive_floor = neutral - (neutral - base_floor) * confidence_factor
        adaptive_ceiling = neutral + (base_ceiling - neutral) * confidence_factor
        
        logger.debug(
            f"Adaptive calibration: confidence={confidence_level:.4f}, "
            f"floor {base_floor:.4f} -> {adaptive_floor:.4f}, "
            f"ceiling {base_ceiling:.4f} -> {adaptive_ceiling:.4f}"
        )
        
        calibrated = calibrate_probabilities(
            raw_probs,
            floor=adaptive_floor,
            ceiling=adaptive_ceiling
        )
        
        return calibrated
        
    except ProbabilityComputationError:
        raise
    except Exception as e:
        logger.error(f"Error in adaptive calibration: {str(e)}")
        raise ProbabilityComputationError(
            f"Failed to apply adaptive calibration: {str(e)}",
            details={"error_type": type(e).__name__}
        )


def recalibrate_from_outcomes(
    probabilities: Dict[str, float],
    outcomes: Dict[str, bool],
    learning_rate: float = 0.1
) -> Dict[str, float]:
    """
    Recalibrate probabilities based on observed outcomes.
    
    Bayesian-style updating for model improvement.
    
    Args:
        probabilities: Current probability estimates
        outcomes: Observed outcomes (True/False)
        learning_rate: How quickly to adapt [0, 1]
        
    Returns:
        Updated probabilities
    """
    try:
        if not (0 <= learning_rate <= 1):
            raise ProbabilityComputationError(
                f"Learning rate must be in [0, 1], got {learning_rate}"
            )
        
        updated = {}
        
        for key, prob in probabilities.items():
            if key in outcomes:
                outcome = outcomes[key]
                
                # Update towards observed outcome
                if outcome:
                    # Outcome was true, increase probability
                    updated[key] = prob + learning_rate * (1 - prob)
                else:
                    # Outcome was false, decrease probability
                    updated[key] = prob - learning_rate * prob
                
                updated[key] = float(np.clip(updated[key], 0, 1))
                
                logger.debug(
                    f"Updated {key}: {prob:.4f} -> {updated[key]:.4f} "
                    f"(outcome={outcome})"
                )
            else:
                updated[key] = prob
        
        return updated
        
    except Exception as e:
        logger.error(f"Error in outcome-based recalibration: {e}")
        raise

