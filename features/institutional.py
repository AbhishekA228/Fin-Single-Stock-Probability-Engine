"""
Institutional participation features
Detects institutional presence and ownership patterns
"""

import logging
from typing import Dict, Any, Optional
from core.exceptions import FeatureComputationError

logger = logging.getLogger(__name__)


def institutional_signal(
    info: Optional[Dict[str, Any]],
    default_score: float = 0.5
) -> float:
    """
    Calculate institutional participation score.
    
    Based on percentage of shares held by institutions:
    - > 70%: Very high (0.7)
    - 50-70%: High (0.6)
    - 30-50%: Moderate (0.5)
    - < 30%: Low (0.4)
    
    Args:
        info: Company info dict from yfinance
        default_score: Score to return if data unavailable
        
    Returns:
        Institutional signal score in [0, 1]
        
    Raises:
        FeatureComputationError: If computation fails unexpectedly
    """
    try:
        if info is None or not isinstance(info, dict):
            logger.warning("Company info unavailable, using default institutional score")
            return default_score
        
        ownership = info.get("heldPercentInstitutions", None)
        
        if ownership is None:
            logger.warning("Institutional ownership data unavailable")
            return default_score
        
        # Validate ownership percentage
        if not (0 <= ownership <= 1):
            logger.warning(f"Invalid institutional ownership value: {ownership}")
            return default_score
        
        # Score based on ownership tiers
        if ownership > 0.70:
            score = 0.70  # Very high institutional participation
        elif ownership > 0.50:
            score = 0.60  # High institutional participation
        elif ownership > 0.30:
            score = 0.50  # Moderate institutional participation
        elif ownership > 0.10:
            score = 0.40  # Low institutional participation
        else:
            score = 0.30  # Very low institutional participation
        
        logger.debug(
            f"Institutional signal: ownership={ownership:.2%}, score={score:.4f}"
        )
        return float(score)
        
    except Exception as e:
        logger.error(f"Error computing institutional signal: {str(e)}")
        raise FeatureComputationError(
            f"Failed to compute institutional signal: {str(e)}",
            feature="institutional",
            details={"error_type": type(e).__name__}
        )


def insider_ownership_score(
    info: Optional[Dict[str, Any]],
    default_score: float = 0.5
) -> float:
    """
    Calculate insider ownership score.
    
    High insider ownership can indicate management confidence.
    
    Args:
        info: Company info dict
        default_score: Default score
        
    Returns:
        Insider ownership score in [0, 1]
    """
    try:
        if info is None:
            return default_score
        
        ownership = info.get("heldPercentInsiders", None)
        
        if ownership is None:
            return default_score
        
        # Validate
        if not (0 <= ownership <= 1):
            return default_score
        
        # Score: higher insider ownership = higher score (confidence signal)
        if ownership > 0.30:
            score = 0.75
        elif ownership > 0.20:
            score = 0.65
        elif ownership > 0.10:
            score = 0.55
        elif ownership > 0.05:
            score = 0.45
        else:
            score = 0.35
        
        logger.debug(f"Insider ownership score: {ownership:.2%}, score={score:.4f}")
        return float(score)
        
    except Exception as e:
        logger.warning(f"Error computing insider ownership score: {e}")
        return default_score


def public_ownership_score(
    info: Optional[Dict[str, Any]],
    default_score: float = 0.5
) -> float:
    """
    Calculate public/retail ownership score.
    
    Args:
        info: Company info dict
        default_score: Default score
        
    Returns:
        Public ownership score in [0, 1]
    """
    try:
        if info is None:
            return default_score
        
        public_ownership = info.get("heldPercentPublic", None)
        
        if public_ownership is None:
            return default_score
        
        if not (0 <= public_ownership <= 1):
            return default_score
        
        # Score: retail participation signal
        if public_ownership > 0.50:
            score = 0.60  # High retail interest
        elif public_ownership > 0.30:
            score = 0.50
        else:
            score = 0.40  # Lower retail participation
        
        logger.debug(f"Public ownership score: {public_ownership:.2%}, score={score:.4f}")
        return float(score)
        
    except Exception as e:
        logger.warning(f"Error computing public ownership score: {e}")
        return default_score


def shareholder_structure_score(
    info: Optional[Dict[str, Any]],
    default_score: float = 0.5
) -> float:
    """
    Calculate overall shareholder structure score.
    
    Combines institutional, insider, and public ownership metrics.
    
    Args:
        info: Company info dict
        default_score: Default score
        
    Returns:
        Combined shareholder score in [0, 1]
    """
    try:
        if info is None:
            return default_score
        
        institutional = institutional_signal(info, default_score)
        insider = insider_ownership_score(info, default_score)
        public = public_ownership_score(info, default_score)
        
        # Weighted combination
        # Institutional participation is most important
        combined = (institutional * 0.5 + insider * 0.3 + public * 0.2)
        
        logger.debug(
            f"Shareholder structure: institutional={institutional:.3f}, "
            f"insider={insider:.3f}, public={public:.3f}, combined={combined:.3f}"
        )
        
        return float(combined)
        
    except Exception as e:
        logger.warning(f"Error computing shareholder structure: {e}")
        return default_score

