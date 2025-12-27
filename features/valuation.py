"""
Valuation feature
Calculates valuation attractiveness score based on P/E and other multiples
"""

import logging
from typing import Dict, Any, Optional
import numpy as np
from core.exceptions import FeatureComputationError

logger = logging.getLogger(__name__)


def valuation_score(
    info: Optional[Dict[str, Any]],
    default_score: float = 0.5
) -> float:
    """
    Calculate valuation attractiveness score.
    
    Based on trailing P/E ratio:
    - P/E < 15: Attractive (0.7)
    - P/E 15-25: Fair (0.55)
    - P/E > 25: Expensive (0.3)
    
    Args:
        info: Company info dict from yfinance
        default_score: Score to return if data unavailable
        
    Returns:
        Valuation score in [0, 1]
        
    Raises:
        FeatureComputationError: If computation fails unexpectedly
    """
    try:
        if info is None or not isinstance(info, dict):
            logger.warning("Company info unavailable, using default valuation score")
            return default_score
        
        pe = info.get("trailingPE", None)
        
        if pe is None:
            logger.warning("Trailing P/E not available, trying forward P/E")
            pe = info.get("forwardPE", None)
        
        if pe is None or pe <= 0:
            logger.warning("P/E ratio not available or invalid, using default score")
            return default_score
        
        # Valuation tier logic
        if pe < 12:
            score = 0.75  # Very attractive
        elif pe < 15:
            score = 0.70  # Attractive
        elif pe < 20:
            score = 0.60  # Reasonable
        elif pe < 25:
            score = 0.55  # Fair
        elif pe < 30:
            score = 0.40  # Expensive
        else:
            score = 0.25  # Very expensive
        
        logger.debug(f"Valuation score: P/E={pe:.2f}, score={score:.4f}")
        return float(score)
        
    except Exception as e:
        logger.error(f"Error computing valuation score: {str(e)}")
        raise FeatureComputationError(
            f"Failed to compute valuation score: {str(e)}",
            feature="valuation",
            details={"error_type": type(e).__name__}
        )


def pb_ratio_score(
    info: Optional[Dict[str, Any]],
    default_score: float = 0.5
) -> float:
    """
    Calculate Price-to-Book ratio score.
    
    Args:
        info: Company info dict
        default_score: Default score
        
    Returns:
        P/B score in [0, 1]
    """
    try:
        if info is None:
            return default_score
        
        pb = info.get("priceToBook", None)
        
        if pb is None or pb <= 0:
            return default_score
        
        # P/B scoring
        if pb < 1.0:
            score = 0.80
        elif pb < 2.0:
            score = 0.65
        elif pb < 3.0:
            score = 0.55
        elif pb < 4.0:
            score = 0.40
        else:
            score = 0.25
        
        logger.debug(f"P/B score: P/B={pb:.2f}, score={score:.4f}")
        return float(score)
        
    except Exception as e:
        logger.warning(f"Error computing P/B score: {e}")
        return default_score


def peg_ratio_score(
    info: Optional[Dict[str, Any]],
    default_score: float = 0.5
) -> float:
    """
    Calculate PEG ratio score (P/E to Growth ratio).
    
    PEG < 1: Undervalued relative to growth
    PEG 1-2: Fairly valued
    PEG > 2: Overvalued relative to growth
    
    Args:
        info: Company info dict
        default_score: Default score
        
    Returns:
        PEG score in [0, 1]
    """
    try:
        if info is None:
            return default_score
        
        peg = info.get("pegRatio", None)
        
        if peg is None or peg <= 0:
            return default_score
        
        # PEG scoring
        if peg < 0.8:
            score = 0.75
        elif peg < 1.0:
            score = 0.65
        elif peg < 1.5:
            score = 0.60
        elif peg < 2.0:
            score = 0.50
        else:
            score = 0.30
        
        logger.debug(f"PEG score: PEG={peg:.2f}, score={score:.4f}")
        return float(score)
        
    except Exception as e:
        logger.warning(f"Error computing PEG score: {e}")
        return default_score


def combined_valuation_score(
    info: Optional[Dict[str, Any]],
    pe_weight: float = 0.5,
    pb_weight: float = 0.3,
    peg_weight: float = 0.2,
    default_score: float = 0.5
) -> float:
    """
    Calculate combined valuation score from multiple metrics.
    
    Args:
        info: Company info dict
        pe_weight: Weight for P/E score
        pb_weight: Weight for P/B score
        peg_weight: Weight for PEG score
        default_score: Default score
        
    Returns:
        Combined valuation score in [0, 1]
    """
    try:
        pe_score = valuation_score(info, default_score)
        pb_score = pb_ratio_score(info, default_score)
        peg_score = peg_ratio_score(info, default_score)
        
        total_weight = pe_weight + pb_weight + peg_weight
        weighted_score = (
            pe_score * pe_weight +
            pb_score * pb_weight +
            peg_score * peg_weight
        ) / total_weight
        
        logger.debug(
            f"Combined valuation: P/E={pe_score:.3f}, P/B={pb_score:.3f}, "
            f"PEG={peg_score:.3f}, combined={weighted_score:.3f}"
        )
        
        return float(np.clip(weighted_score, 0.0, 1.0))
        
    except Exception as e:
        logger.warning(f"Error computing combined valuation score: {e}")
        return default_score

