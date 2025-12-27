"""
Risk assessment features
Calculates drawdown risk, volatility, and other risk metrics
"""

import logging
from typing import Optional, Tuple
import numpy as np
import pandas as pd
from core.exceptions import FeatureComputationError

logger = logging.getLogger(__name__)


def drawdown_risk(
    prices: Optional[pd.Series],
    default_score: float = 0.5
) -> float:
    """
    Calculate drawdown risk score.
    
    Based on maximum historical drawdown:
    - Max DD > 30%: High risk (0.8)
    - Max DD 20-30%: Medium-High risk (0.6)
    - Max DD < 20%: Lower risk (0.3)
    
    Args:
        prices: Price series
        default_score: Score to return if data unavailable
        
    Returns:
        Drawdown risk score in [0, 1]
        
    Raises:
        FeatureComputationError: If computation fails unexpectedly
    """
    try:
        if prices is None or prices.empty or len(prices) < 2:
            logger.warning("Price data unavailable, using default drawdown risk")
            return default_score
        
        # Calculate running maximum
        running_max = prices.expanding().max()
        
        # Calculate drawdown from running maximum
        drawdown = (prices - running_max) / running_max
        
        # Get maximum drawdown (most negative)
        max_dd = drawdown.min()
        
        logger.debug(f"Maximum drawdown: {max_dd:.4f} ({max_dd*100:.2f}%)")
        
        # Score based on magnitude
        if max_dd < -0.30:
            score = 0.80  # High risk
        elif max_dd < -0.20:
            score = 0.60  # Medium risk
        elif max_dd < -0.10:
            score = 0.40  # Moderate risk
        else:
            score = 0.25  # Lower risk
        
        logger.debug(f"Drawdown risk score: {score:.4f}")
        return float(score)
        
    except Exception as e:
        logger.error(f"Error computing drawdown risk: {str(e)}")
        raise FeatureComputationError(
            f"Failed to compute drawdown risk: {str(e)}",
            feature="drawdown_risk",
            details={"error_type": type(e).__name__}
        )


def volatility_score(
    prices: Optional[pd.Series],
    window: int = 20,
    default_score: float = 0.5
) -> float:
    """
    Calculate volatility score.
    
    Higher volatility = higher risk = higher score.
    
    Args:
        prices: Price series
        window: Rolling window for volatility calculation
        default_score: Default score
        
    Returns:
        Volatility score in [0, 1]
    """
    try:
        if prices is None or prices.empty or len(prices) < window:
            return default_score
        
        # Calculate daily returns
        returns = prices.pct_change()
        
        # Calculate rolling volatility
        rolling_vol = returns.rolling(window=window).std()
        
        # Use most recent volatility
        current_vol = rolling_vol.iloc[-1]
        
        if pd.isna(current_vol) or current_vol <= 0:
            return default_score
        
        # Typical Indian stock volatility is 20-30%
        # Normalize relative to baseline
        baseline_vol = 0.25  # 25% annual equivalent
        
        # Score: higher vol = higher score
        vol_ratio = current_vol / baseline_vol
        score = min(1.0, vol_ratio)
        
        logger.debug(f"Volatility score: current_vol={current_vol:.4f}, score={score:.4f}")
        return float(score)
        
    except Exception as e:
        logger.warning(f"Error computing volatility score: {e}")
        return default_score


def var_score(
    prices: Optional[pd.Series],
    confidence: float = 0.95,
    default_score: float = 0.5
) -> float:
    """
    Calculate Value-at-Risk score.
    
    Calculates potential loss at given confidence level.
    
    Args:
        prices: Price series
        confidence: Confidence level (0.95 for 95% VaR)
        default_score: Default score
        
    Returns:
        VaR score in [0, 1] (higher = more risk)
    """
    try:
        if prices is None or prices.empty or len(prices) < 30:
            return default_score
        
        returns = prices.pct_change().dropna()
        
        # Calculate VaR
        var = np.percentile(returns, (1 - confidence) * 100)
        
        # Convert to probability (absolute value, higher = more risk)
        var_abs = abs(var)
        
        # Score based on VaR magnitude
        if var_abs > 0.10:
            score = 0.75
        elif var_abs > 0.07:
            score = 0.55
        elif var_abs > 0.05:
            score = 0.40
        else:
            score = 0.25
        
        logger.debug(f"VaR score: var={var:.4f}, score={score:.4f}")
        return float(score)
        
    except Exception as e:
        logger.warning(f"Error computing VaR score: {e}")
        return default_score


def sharpe_ratio_score(
    prices: Optional[pd.Series],
    risk_free_rate: float = 0.05,
    periods_per_year: int = 252,
    default_score: float = 0.5
) -> float:
    """
    Calculate risk-adjusted return score using Sharpe ratio.
    
    Higher Sharpe = better risk-adjusted returns = higher score.
    
    Args:
        prices: Price series
        risk_free_rate: Annual risk-free rate
        periods_per_year: Trading periods per year
        default_score: Default score
        
    Returns:
        Risk-adjusted score in [0, 1]
    """
    try:
        if prices is None or prices.empty or len(prices) < 30:
            return default_score
        
        returns = prices.pct_change().dropna()
        
        # Annualize
        annual_return = returns.mean() * periods_per_year
        annual_vol = returns.std() * np.sqrt(periods_per_year)
        
        if annual_vol == 0:
            return default_score
        
        # Calculate Sharpe
        sharpe = (annual_return - risk_free_rate) / annual_vol
        
        # Score: higher Sharpe = higher score
        # Typical good Sharpe > 1.0
        score = min(1.0, max(0.0, (sharpe + 1) / 2))
        
        logger.debug(f"Sharpe ratio score: sharpe={sharpe:.4f}, score={score:.4f}")
        return float(score)
        
    except Exception as e:
        logger.warning(f"Error computing Sharpe ratio score: {e}")
        return default_score


def combined_risk_score(
    prices: Optional[pd.Series],
    dd_weight: float = 0.5,
    vol_weight: float = 0.3,
    var_weight: float = 0.2,
    default_score: float = 0.5
) -> float:
    """
    Calculate combined risk score from multiple metrics.
    
    Args:
        prices: Price series
        dd_weight: Weight for drawdown risk
        vol_weight: Weight for volatility
        var_weight: Weight for VaR
        default_score: Default score
        
    Returns:
        Combined risk score in [0, 1]
    """
    try:
        dd_score = drawdown_risk(prices, default_score)
        vol_score = volatility_score(prices, default_score=default_score)
        var_score_val = var_score(prices, default_score=default_score)
        
        total_weight = dd_weight + vol_weight + var_weight
        combined = (
            dd_score * dd_weight +
            vol_score * vol_weight +
            var_score_val * var_weight
        ) / total_weight
        
        logger.debug(
            f"Combined risk: DD={dd_score:.3f}, Vol={vol_score:.3f}, "
            f"VaR={var_score_val:.3f}, combined={combined:.3f}"
        )
        
        return float(np.clip(combined, 0.0, 1.0))
        
    except Exception as e:
        logger.warning(f"Error computing combined risk score: {e}")
        return default_score

