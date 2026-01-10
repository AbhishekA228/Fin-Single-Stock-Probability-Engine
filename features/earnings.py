"""
Earnings momentum feature
Calculates earnings growth momentum score
"""

import logging
from typing import Optional
import numpy as np
import pandas as pd
from core.exceptions import FeatureComputationError

logger = logging.getLogger(__name__)


def earnings_momentum(
    financials: Optional[pd.DataFrame],
    default_score: float = 0.5
) -> float:
    """
    Calculate earnings momentum score.
    
    Measures the growth rate of net income over available periods.
    Scores normalized to [0, 1] range where 0.5 = neutral.
    
    Args:
        financials: Income statement DataFrame from yfinance
        default_score: Score to return if data unavailable
        
    Returns:
        Earnings momentum score in [0, 1]
        
    Raises:
        FeatureComputationError: If computation fails unexpectedly
    """
    try:
        if financials is None or financials.empty:
            logger.warning("Financials data unavailable, using default earnings score")
            return default_score
        
        try:
            # Get Net Income row
            if "Net Income" not in financials.index:
                logger.warning("Net Income not found in financials, using default score")
                return default_score
            
            eps = financials.loc["Net Income"]
            
            # Filter out zero or negative values for growth calculation
            eps_positive = eps[eps > 0]
            
            if len(eps_positive) < 2:
                logger.warning("Insufficient positive earnings data, using default score")
                return default_score
            
            # Calculate period-over-period growth rates
            growth_rates = eps_positive.pct_change()
            growth_rates = growth_rates.dropna()
            
            if growth_rates.empty:
                logger.warning("No growth rates calculated, using default score")
                return default_score
            
            # Mean growth rate
            mean_growth = growth_rates.mean()
            
            # Avoid extreme values using hyperbolic tangent
            # Squash to [-1, 1] range, then to [0, 1]
            score = np.tanh(mean_growth * 3)
            normalized_score = float((score + 1) / 2)
            
            # Clamp to [0, 1]
            normalized_score = np.clip(normalized_score, 0.0, 1.0)
            
            logger.debug(
                f"Earnings momentum: mean_growth={mean_growth:.4f}, "
                f"raw_score={score:.4f}, normalized={normalized_score:.4f}"
            )
            
            return normalized_score
            
        except KeyError as e:
            logger.warning(f"Required financial metric not found: {e}")
            return default_score
            
    except Exception as e:
        logger.error(f"Error computing earnings momentum: {str(e)}")
        raise FeatureComputationError(
            f"Failed to compute earnings momentum: {str(e)}",
            feature="earnings_momentum",
            details={"error_type": type(e).__name__}
        )


def earnings_volatility(
    financials: Optional[pd.DataFrame],
    default_score: float = 0.5
) -> float:
    """
    Calculate earnings volatility/stability score.
    
    Lower volatility = higher score (more stable).
    
    Args:
        financials: Income statement DataFrame
        default_score: Score to return if data unavailable
        
    Returns:
        Earnings volatility score in [0, 1]
    """
    try:
        if financials is None or financials.empty:
            return default_score
        
        if "Net Income" not in financials.index:
            return default_score
        
        eps = financials.loc["Net Income"]
        eps_positive = eps[eps > 0]
        
        if len(eps_positive) < 2:
            return default_score
        
        # Calculate coefficient of variation
        cv = eps_positive.std() / eps_positive.mean()
        
        # Inverse: lower volatility = higher score
        stability_score = np.exp(-cv)
        stability_score = float(np.clip(stability_score, 0.0, 1.0))
        
        logger.debug(f"Earnings volatility: cv={cv:.4f}, score={stability_score:.4f}")
        
        return stability_score
        
    except Exception as e:
        logger.warning(f"Error computing earnings volatility: {e}")
        return default_score


def earnings_trend(
    financials: Optional[pd.DataFrame],
    periods: int = 4,
    default_score: float = 0.5
) -> float:
    """
    Calculate recent earnings trend.
    
    Evaluates if earnings are improving or deteriorating in recent periods.
    
    Args:
        financials: Income statement DataFrame
        periods: Number of recent periods to evaluate
        default_score: Score to return if data unavailable
        
    Returns:
        Earnings trend score in [0, 1]
    """
    try:
        if financials is None or financials.empty:
            return default_score
        
        if "Net Income" not in financials.index:
            return default_score
        
        eps = financials.loc["Net Income"].iloc[:periods]
        eps_positive = eps[eps > 0]
        
        if len(eps_positive) < 2:
            return default_score
        
        # Linear regression on recent periods
        x = np.arange(len(eps_positive))
        y = eps_positive.values
        
        slope = np.polyfit(x, y, 1)[0]
        mean_eps = y.mean()
        
        # Trend strength: normalized slope
        trend_strength = slope / mean_eps if mean_eps != 0 else 0
        
        trend_score = np.tanh(trend_strength * 2)
        normalized_score = float((trend_score + 1) / 2)
        normalized_score = np.clip(normalized_score, 0.0, 1.0)
        
        logger.debug(
            f"Earnings trend: slope={slope:.2f}, trend_strength={trend_strength:.4f}, "
            f"score={normalized_score:.4f}"
        )
        
        return normalized_score
        
    except Exception as e:
        logger.warning(f"Error computing earnings trend: {e}")
        return default_score

