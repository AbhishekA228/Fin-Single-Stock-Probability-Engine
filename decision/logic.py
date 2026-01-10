"""
Decision logic module
Converts probability estimates into actionable investment guidance
"""

import logging
from typing import Dict, Optional, Tuple
from core.exceptions import AnalysisError

logger = logging.getLogger(__name__)


# Decision thresholds
ENTER_PROB_THRESHOLD = 0.65
HOLD_PROB_THRESHOLD = 0.55
REDUCE_DRAWDOWN_THRESHOLD = 0.25
AVOID_PROB_THRESHOLD = 0.40


def guidance(
    probs: Dict[str, float],
    outperform_threshold: float = ENTER_PROB_THRESHOLD,
    hold_threshold: float = HOLD_PROB_THRESHOLD,
    drawdown_threshold: float = REDUCE_DRAWDOWN_THRESHOLD
) -> str:
    """
    Generate investment guidance from probability estimates.
    
    Decision rules:
    - ENTER/ADD: High outperformance probability + low drawdown risk
    - HOLD: Positive but moderate outperformance probability
    - REDUCE/EXIT: High drawdown risk or low outperformance
    - AVOID: Very low conviction
    
    Args:
        probs: Dictionary with probabilities
        outperform_threshold: Threshold for high outperformance prob
        hold_threshold: Threshold for hold decision
        drawdown_threshold: Threshold for drawdown risk concern
        
    Returns:
        String guidance: ENTER/ADD, HOLD, REDUCE/EXIT, AVOID
        
    Raises:
        AnalysisError: If guidance computation fails
    """
    try:
        if not probs or "outperformance" not in probs or "drawdown_risk" not in probs:
            raise AnalysisError(
                "Invalid probabilities dictionary for guidance",
                details={"provided_keys": list(probs.keys()) if probs else []}
            )
        
        outperformance = probs.get("outperformance", 0.5)
        drawdown_risk = probs.get("drawdown_risk", 0.5)
        positive_return = probs.get("positive_return", 0.5)
        
        logger.debug(
            f"Generating guidance: outperformance={outperformance:.3f}, "
            f"drawdown_risk={drawdown_risk:.3f}, positive_return={positive_return:.3f}"
        )
        
        # Decision logic
        if outperformance > outperform_threshold and drawdown_risk < drawdown_threshold:
            action = "ENTER / ADD"
            logger.info(f"Decision: {action} (strong conviction)")
            
        elif positive_return > outperform_threshold and drawdown_risk < drawdown_threshold:
            action = "ENTER / ADD"
            logger.info(f"Decision: {action} (positive return probability)")
            
        elif outperformance > hold_threshold and drawdown_risk < (drawdown_threshold + 0.1):
            action = "HOLD"
            logger.info(f"Decision: {action} (moderate conviction)")
            
        elif drawdown_risk > drawdown_threshold:
            action = "REDUCE / EXIT"
            logger.info(f"Decision: {action} (elevated drawdown risk)")
            
        elif outperformance < AVOID_PROB_THRESHOLD:
            action = "AVOID"
            logger.info(f"Decision: {action} (low conviction)")
            
        else:
            action = "HOLD"
            logger.info(f"Decision: {action} (neutral conviction)")
        
        return action
        
    except AnalysisError:
        raise
    except Exception as e:
        logger.error(f"Error generating guidance: {str(e)}")
        raise AnalysisError(
            f"Failed to generate guidance: {str(e)}",
            details={"error_type": type(e).__name__}
        )


def generate_detailed_guidance(
    probs: Dict[str, float],
    scores: Optional[Dict[str, float]] = None
) -> Dict[str, str]:
    """
    Generate detailed guidance with rationale.
    
    Args:
        probs: Probability estimates
        scores: Feature scores for rationale
        
    Returns:
        Dictionary with action and rationale
    """
    try:
        action = guidance(probs)
        
        outperformance = probs.get("outperformance", 0.5)
        drawdown_risk = probs.get("drawdown_risk", 0.5)
        positive_return = probs.get("positive_return", 0.5)
        
        # Generate rationale based on signals
        rationale_parts = []
        
        if outperformance > 0.60:
            rationale_parts.append(f"Strong outperformance probability ({outperformance:.1%})")
        elif outperformance > 0.50:
            rationale_parts.append(f"Moderate outperformance probability ({outperformance:.1%})")
        else:
            rationale_parts.append(f"Weak outperformance probability ({outperformance:.1%})")
        
        if drawdown_risk < 0.30:
            rationale_parts.append("Controlled drawdown risk")
        elif drawdown_risk > 0.50:
            rationale_parts.append(f"Elevated drawdown risk ({drawdown_risk:.1%})")
        
        if positive_return > 0.70:
            rationale_parts.append(f"High positive return probability ({positive_return:.1%})")
        
        rationale = " | ".join(rationale_parts)
        
        return {
            "action": action,
            "rationale": rationale,
            "outperformance_prob": f"{outperformance:.1%}",
            "drawdown_risk_prob": f"{drawdown_risk:.1%}",
            "positive_return_prob": f"{positive_return:.1%}"
        }
        
    except Exception as e:
        logger.error(f"Error generating detailed guidance: {str(e)}")
        return {
            "action": "HOLD",
            "rationale": "Unable to generate guidance due to error",
            "error": str(e)
        }


def confidence_adjusted_guidance(
    probs: Dict[str, float],
    confidence: float
) -> Tuple[str, float]:
    """
    Adjust guidance based on confidence level.
    
    When confidence is low, default to more conservative actions.
    
    Args:
        probs: Probability estimates
        confidence: Confidence level [0, 1]
        
    Returns:
        Tuple of (action, adjusted_confidence)
    """
    try:
        base_action = guidance(probs)
        
        # Adjust thresholds based on confidence
        if confidence < 0.4:
            # Low confidence: conservative
            if base_action == "ENTER / ADD":
                action = "HOLD"
            elif base_action == "AVOID":
                action = "REDUCE / EXIT"
            else:
                action = base_action
        else:
            action = base_action
        
        adjusted_confidence = confidence if base_action == action else confidence * 0.7
        
        logger.debug(
            f"Confidence-adjusted guidance: {base_action} -> {action} "
            f"(confidence={confidence:.3f})"
        )
        
        return action, adjusted_confidence
        
    except Exception as e:
        logger.error(f"Error in confidence-adjusted guidance: {e}")
        return "HOLD", 0.5


def position_recommendation(
    guidance_action: str,
    capital: float,
    drawdown_risk: float,
    time_horizon_months: int = 6
) -> Dict[str, float]:
    """
    Generate position recommendation based on guidance.
    
    Args:
        guidance_action: Action from guidance()
        capital: Available capital
        drawdown_risk: Drawdown risk probability
        time_horizon_months: Investment horizon
        
    Returns:
        Dictionary with position sizing details
    """
    try:
        # Base allocation by action
        action_allocation = {
            "ENTER / ADD": 0.30,
            "HOLD": 0.15,
            "REDUCE / EXIT": 0.05,
            "AVOID": 0.00
        }
        
        base_allocation = action_allocation.get(guidance_action, 0.10)
        
        # Adjust for drawdown risk
        risk_multiplier = max(0.3, 1.0 - drawdown_risk)
        
        # Adjust for time horizon (longer = can take more risk)
        horizon_multiplier = min(1.0, time_horizon_months / 6.0)
        
        # Final allocation
        allocation = base_allocation * risk_multiplier * horizon_multiplier
        allocation = min(1.0, max(0.0, allocation))
        
        position_size = capital * allocation
        
        return {
            "base_allocation": base_allocation,
            "risk_adjustment": risk_multiplier,
            "horizon_adjustment": horizon_multiplier,
            "final_allocation": allocation,
            "position_size": position_size
        }
        
    except Exception as e:
        logger.error(f"Error generating position recommendation: {e}")
        return {
            "base_allocation": 0.0,
            "final_allocation": 0.0,
            "position_size": 0.0
        }

