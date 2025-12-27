"""
Position sizing module
Calculates optimal position sizes based on risk parameters
"""

import logging
from typing import Dict, Optional, Tuple
import numpy as np
from core.exceptions import AnalysisError
from config.settings import settings

logger = logging.getLogger(__name__)


# Position sizing constants
MIN_POSITION_SIZE = 0.01  # Minimum 1% of capital
MAX_POSITION_SIZE = 0.50  # Maximum 50% of capital
BASE_ALLOCATION = 0.25   # Base 25% allocation


def position_size(
    capital: float,
    drawdown_risk: float,
    base_allocation: float = BASE_ALLOCATION
) -> float:
    """
    Calculate position size based on capital and risk.
    
    Simpler original method: allocate base amount, adjust down for risk.
    
    Args:
        capital: Available capital
        drawdown_risk: Drawdown risk probability [0, 1]
        base_allocation: Base allocation percentage
        
    Returns:
        Position size in currency units
        
    Raises:
        AnalysisError: If calculation fails
    """
    try:
        if capital <= 0:
            raise AnalysisError(
                f"Capital must be positive, got {capital}",
                details={"capital": capital}
            )
        
        if not (0 <= drawdown_risk <= 1):
            raise AnalysisError(
                f"Drawdown risk must be in [0, 1], got {drawdown_risk}",
                details={"drawdown_risk": drawdown_risk}
            )
        
        # Adjust base allocation by drawdown risk
        # Higher drawdown risk = lower allocation
        adjusted_allocation = base_allocation * (1 - drawdown_risk)
        
        # Clamp to reasonable bounds
        adjusted_allocation = np.clip(adjusted_allocation, MIN_POSITION_SIZE, MAX_POSITION_SIZE)
        
        position = capital * adjusted_allocation
        position = round(position, 2)
        
        logger.info(
            f"Position sizing: capital={capital:.2f}, drawdown_risk={drawdown_risk:.3f}, "
            f"allocation={adjusted_allocation:.3f}, position={position:.2f}"
        )
        
        return float(position)
        
    except AnalysisError:
        raise
    except Exception as e:
        logger.error(f"Error calculating position size: {str(e)}")
        raise AnalysisError(
            f"Failed to calculate position size: {str(e)}",
            details={"error_type": type(e).__name__}
        )


def kelly_position_size(
    capital: float,
    win_probability: float,
    average_win: float = 1.2,
    average_loss: float = 0.9
) -> float:
    """
    Calculate position size using Kelly Criterion.
    
    Kelly Formula: f = (p * b - q) / b
    where p = win probability, b = win/loss ratio, q = loss probability
    
    Args:
        capital: Available capital
        win_probability: Probability of gain [0, 1]
        average_win: Average multiple if win (e.g., 1.2 = +20%)
        average_loss: Average multiple if loss (e.g., 0.9 = -10%)
        
    Returns:
        Position size based on Kelly Criterion
    """
    try:
        if not (0 < capital):
            raise AnalysisError("Capital must be positive")
        
        if not (0 <= win_probability <= 1):
            raise AnalysisError("Win probability must be in [0, 1]")
        
        loss_probability = 1 - win_probability
        
        if average_win <= 1 or average_loss >= 1:
            raise AnalysisError("Invalid win/loss multiples")
        
        # Win and loss amounts
        b = average_win / average_loss - 1  # Odds ratio
        
        # Kelly fraction
        kelly_fraction = (win_probability * b - loss_probability) / b
        
        # Never risk more than half Kelly for safety
        kelly_fraction = kelly_fraction / 2
        
        # Clamp
        kelly_fraction = np.clip(kelly_fraction, 0, MAX_POSITION_SIZE)
        
        position = capital * kelly_fraction
        position = round(position, 2)
        
        logger.debug(
            f"Kelly sizing: win_prob={win_probability:.3f}, "
            f"kelly_fraction={kelly_fraction:.3f}, position={position:.2f}"
        )
        
        return float(position)
        
    except Exception as e:
        logger.warning(f"Error in Kelly calculation: {e}, using base sizing")
        return position_size(capital, 1 - win_probability)


def risk_parity_position_size(
    capital: float,
    volatility: float,
    target_risk: float = 0.01
) -> float:
    """
    Calculate position size using risk parity principle.
    
    Size position so that dollar risk = target_risk * capital
    
    Args:
        capital: Available capital
        volatility: Expected volatility (e.g., 0.20 for 20%)
        target_risk: Target risk as % of capital
        
    Returns:
        Position size
    """
    try:
        if capital <= 0 or volatility <= 0:
            raise AnalysisError("Capital and volatility must be positive")
        
        if not (0 < target_risk < 1):
            raise AnalysisError("Target risk must be in (0, 1)")
        
        # Dollar risk = position_size * volatility
        # Solve for position_size
        risk_budget = capital * target_risk
        position = risk_budget / volatility
        
        # Clamp to max allocation
        max_position = capital * MAX_POSITION_SIZE
        position = min(position, max_position)
        position = round(position, 2)
        
        logger.debug(
            f"Risk parity sizing: volatility={volatility:.3f}, "
            f"target_risk={target_risk:.3f}, position={position:.2f}"
        )
        
        return float(position)
        
    except Exception as e:
        logger.warning(f"Error in risk parity calculation: {e}")
        return position_size(capital, 0.5)


def dynamic_position_size(
    capital: float,
    outperformance_prob: float,
    drawdown_risk: float,
    confidence: float,
    volatility: Optional[float] = None
) -> Dict[str, float]:
    """
    Calculate comprehensive position sizing with multiple methods.
    
    Args:
        capital: Available capital
        outperformance_prob: Probability of outperformance
        drawdown_risk: Drawdown risk probability
        confidence: Confidence level
        volatility: Optional volatility for risk parity
        
    Returns:
        Dictionary with position sizes from different methods
    """
    try:
        # Method 1: Risk-adjusted base method
        risk_adjusted = position_size(capital, drawdown_risk)
        
        # Method 2: Kelly criterion
        kelly = kelly_position_size(capital, outperformance_prob)
        
        # Method 3: Confidence adjusted
        confidence_adjusted = risk_adjusted * confidence
        
        # Method 4: Risk parity (if volatility provided)
        if volatility and volatility > 0:
            risk_parity = risk_parity_position_size(capital, volatility)
        else:
            risk_parity = None
        
        # Final recommendation: average of best methods
        methods = [risk_adjusted, kelly, confidence_adjusted]
        if risk_parity:
            methods.append(risk_parity)
        
        recommended = np.mean(methods)
        recommended = round(recommended, 2)
        
        result = {
            "risk_adjusted": float(risk_adjusted),
            "kelly_criterion": float(kelly),
            "confidence_adjusted": float(confidence_adjusted),
            "recommended": float(recommended),
            "min_position": float(capital * MIN_POSITION_SIZE),
            "max_position": float(capital * MAX_POSITION_SIZE)
        }
        
        if risk_parity:
            result["risk_parity"] = float(risk_parity)
        
        logger.info(f"Dynamic position sizing: {result}")
        
        return result
        
    except Exception as e:
        logger.error(f"Error in dynamic position sizing: {str(e)}")
        raise AnalysisError(
            f"Failed to calculate dynamic position size: {str(e)}",
            details={"error_type": type(e).__name__}
        )


def position_with_stop_loss(
    capital: float,
    entry_price: float,
    stop_loss_price: float,
    risk_per_trade: float = 0.02
) -> Dict[str, float]:
    """
    Calculate position size based on stop-loss level.
    
    Args:
        capital: Available capital
        entry_price: Entry price
        stop_loss_price: Stop-loss price
        risk_per_trade: Max risk per trade as % of capital
        
    Returns:
        Dictionary with position sizing details
    """
    try:
        if capital <= 0 or entry_price <= 0 or stop_loss_price <= 0:
            raise AnalysisError("All prices must be positive")
        
        risk_per_rupee = abs(entry_price - stop_loss_price) / entry_price
        risk_budget = capital * risk_per_trade
        position = risk_budget / risk_per_rupee
        
        position = round(position, 2)
        
        return {
            "capital": capital,
            "entry_price": entry_price,
            "stop_loss_price": stop_loss_price,
            "risk_per_rupee": risk_per_rupee,
            "risk_budget": round(risk_budget, 2),
            "position_size": float(position),
            "max_loss_on_sl": round(risk_budget, 2)
        }
        
    except Exception as e:
        logger.error(f"Error calculating position with stop loss: {e}")
        raise

