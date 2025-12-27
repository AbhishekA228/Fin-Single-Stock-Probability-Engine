"""
Probability estimation engine
Aggregates feature scores into probability estimates
"""

import logging
from typing import Dict, Optional
import numpy as np
from config.settings import settings
from core.exceptions import ProbabilityComputationError
from core.models import FeatureScores, Probabilities

logger = logging.getLogger(__name__)


def compute_probabilities(scores: Dict[str, float]) -> Dict[str, float]:
    """
    Aggregate feature scores into probability estimates.
    
    Uses weighted averaging of feature scores to estimate:
    - Probability of outperformance vs benchmark
    - Probability of positive returns
    - Probability of drawdown risk
    
    Args:
        scores: Dictionary of feature scores
        
    Returns:
        Dictionary with estimated probabilities
        
    Raises:
        ProbabilityComputationError: If computation fails
    """
    try:
        logger.info("Computing probabilities from feature scores")
        
        # Validate input
        if not scores:
            raise ProbabilityComputationError(
                "Empty feature scores dictionary",
                details={"reason": "No features provided"}
            )
        
        required_features = {"earnings", "valuation", "relative_strength", "risk", "institutional"}
        provided_features = set(scores.keys())
        
        if not provided_features:
            raise ProbabilityComputationError(
                "No features provided",
                details={"required": list(required_features)}
            )
        
        # Get weights
        weights = settings.WEIGHTS
        
        logger.debug(f"Feature scores: {scores}")
        logger.debug(f"Weights: {weights}")
        
        # 1. Probability of Outperformance
        # Aggregate positive indicators
        p_outperform = 0.0
        weight_sum = 0.0
        
        for feature, weight in weights.items():
            if feature in scores:
                score = scores[feature]
                
                # Validate score
                if not (0 <= score <= 1):
                    logger.warning(f"Invalid score for {feature}: {score}, clamping to [0,1]")
                    score = np.clip(score, 0, 1)
                    scores[feature] = score
                
                p_outperform += score * weight
                weight_sum += weight
        
        # Normalize by actual weight sum
        if weight_sum > 0:
            p_outperform = p_outperform / weight_sum
        else:
            p_outperform = 0.5
        
        p_outperform = float(np.clip(p_outperform, 0, 1))
        
        # 2. Probability of Positive Return
        # Strong outperformance indicates positive returns
        # Add buffer for positive bias in markets
        p_positive = min(0.95, p_outperform + 0.10)
        p_positive = float(np.clip(p_positive, 0, 1))
        
        # 3. Drawdown Risk Probability
        # Risk score directly maps to drawdown probability
        p_drawdown = scores.get("risk", 0.5)
        p_drawdown = float(np.clip(p_drawdown, 0, 1))
        
        result = {
            "outperformance": p_outperform,
            "positive_return": p_positive,
            "drawdown_risk": p_drawdown
        }
        
        logger.info(
            f"Computed probabilities: "
            f"outperformance={p_outperform:.4f}, "
            f"positive_return={p_positive:.4f}, "
            f"drawdown_risk={p_drawdown:.4f}"
        )
        
        return result
        
    except ProbabilityComputationError:
        raise
    except Exception as e:
        logger.error(f"Error computing probabilities: {str(e)}")
        raise ProbabilityComputationError(
            f"Failed to compute probabilities: {str(e)}",
            details={"error_type": type(e).__name__}
        )


def compute_confidence(scores: Dict[str, float]) -> float:
    """
    Compute confidence level of probability estimates.
    
    Based on consistency of signals across features.
    
    Args:
        scores: Dictionary of feature scores
        
    Returns:
        Confidence level in [0, 1]
    """
    try:
        if not scores:
            return 0.5
        
        values = list(scores.values())
        
        # Calculate coefficient of variation
        mean_score = np.mean(values)
        std_score = np.std(values)
        
        # Higher CV = lower confidence (signals not aligned)
        cv = std_score / mean_score if mean_score != 0 else 0
        
        # Convert to confidence (inverse of CV)
        confidence = 1 / (1 + cv)
        confidence = float(np.clip(confidence, 0, 1))
        
        logger.debug(
            f"Confidence level: mean={mean_score:.4f}, "
            f"std={std_score:.4f}, cv={cv:.4f}, confidence={confidence:.4f}"
        )
        
        return confidence
        
    except Exception as e:
        logger.warning(f"Error computing confidence: {e}")
        return 0.5


def compute_regime_adjusted_probabilities(
    scores: Dict[str, float],
    market_regime: str = "neutral"
) -> Dict[str, float]:
    """
    Compute regime-adjusted probabilities.
    
    Applies adjustments based on market regime (bull, neutral, bear).
    
    Args:
        scores: Feature scores
        market_regime: Market regime (bull, neutral, bear)
        
    Returns:
        Regime-adjusted probabilities
    """
    try:
        # Get base probabilities
        base_probs = compute_probabilities(scores)
        
        # Regime adjustments
        regime_factors = {
            "bull": {"outperformance": 0.95, "positive_return": 0.95, "drawdown_risk": 0.7},
            "neutral": {"outperformance": 1.0, "positive_return": 1.0, "drawdown_risk": 1.0},
            "bear": {"outperformance": 0.85, "positive_return": 0.75, "drawdown_risk": 1.3},
        }
        
        factors = regime_factors.get(market_regime, regime_factors["neutral"])
        
        adjusted = {}
        for key, value in base_probs.items():
            factor = factors.get(key, 1.0)
            adjusted[key] = float(np.clip(value * factor, 0, 1))
        
        logger.info(
            f"Applied {market_regime} regime adjustments: {adjusted}"
        )
        
        return adjusted
        
    except Exception as e:
        logger.warning(f"Error computing regime-adjusted probabilities: {e}")
        return compute_probabilities(scores)

