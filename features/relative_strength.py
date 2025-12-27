"""
Relative strength features
Calculates relative performance vs benchmark and momentum
"""

import logging
from typing import Optional
import numpy as np
import pandas as pd
from core.exceptions import FeatureComputationError

logger = logging.getLogger(__name__)


def relative_strength_score(
    data: Optional[pd.DataFrame],
    lookback_days: int = 126,
    default_score: float = 0.5
) -> float:
    """
    Measure relative performance vs benchmark over a medium-term horizon.
    
    Calculates the difference in log returns between stock and benchmark
    over the specified lookback period. Normalized to [0, 1] probability space.
    
    Args:
        data: DataFrame with 'Close' and 'Benchmark_Close' columns
        lookback_days: Number of days to look back (~6 months)
        default_score: Score to return if data unavailable
        
    Returns:
        Relative strength score in [0, 1]
        
    Raises:
        FeatureComputationError: If computation fails unexpectedly
    """
    try:
        if data is None or data.empty:
            logger.warning("Market data unavailable, using default relative strength")
            return default_score
        
        if len(data) < lookback_days:
            logger.warning(
                f"Insufficient data for {lookback_days} days lookback "
                f"(have {len(data)} days)"
            )
            return default_score
        
        # Check required columns
        if "Close" not in data.columns or "Benchmark_Close" not in data.columns:
            logger.warning("Required columns missing from market data")
            return default_score
        
        # Calculate log returns over lookback period
        stock_close = data["Close"]
        benchmark_close = data["Benchmark_Close"]
        
        # Use the lookback period
        stock_return = np.log(stock_close.iloc[-1] / stock_close.iloc[-lookback_days])
        benchmark_return = np.log(
            benchmark_close.iloc[-1] / benchmark_close.iloc[-lookback_days]
        )
        
        # Relative performance
        rel_perf = stock_return - benchmark_return
        
        logger.debug(
            f"Relative strength: stock_return={stock_return:.4f}, "
            f"benchmark_return={benchmark_return:.4f}, rel_perf={rel_perf:.4f}"
        )
        
        # Normalize using tanh for stability
        score = np.tanh(rel_perf * 3)
        
        # Map from [-1, 1] to [0, 1]
        normalized_score = (score + 1) / 2
        normalized_score = float(np.clip(normalized_score, 0.0, 1.0))
        
        logger.debug(f"Relative strength score: {normalized_score:.4f}")
        return normalized_score
        
    except Exception as e:
        logger.error(f"Error computing relative strength: {str(e)}")
        raise FeatureComputationError(
            f"Failed to compute relative strength: {str(e)}",
            feature="relative_strength",
            details={"error_type": type(e).__name__}
        )


def momentum_score(
    prices: Optional[pd.Series],
    short_window: int = 20,
    long_window: int = 50,
    default_score: float = 0.5
) -> float:
    """
    Calculate momentum score using short vs long-term averages.
    
    Compares short-term average to long-term average.
    
    Args:
        prices: Price series
        short_window: Short-term moving average window
        long_window: Long-term moving average window
        default_score: Default score
        
    Returns:
        Momentum score in [0, 1]
    """
    try:
        if prices is None or prices.empty or len(prices) < long_window:
            return default_score
        
        sma_short = prices.rolling(window=short_window).mean()
        sma_long = prices.rolling(window=long_window).mean()
        
        # Current momentum: recent vs historical
        current_momentum = (sma_short.iloc[-1] - sma_long.iloc[-1]) / sma_long.iloc[-1]
        
        # Score: positive momentum = higher score
        score = np.tanh(current_momentum * 3)
        normalized_score = (score + 1) / 2
        normalized_score = float(np.clip(normalized_score, 0.0, 1.0))
        
        logger.debug(
            f"Momentum score: momentum={current_momentum:.4f}, score={normalized_score:.4f}"
        )
        return normalized_score
        
    except Exception as e:
        logger.warning(f"Error computing momentum score: {e}")
        return default_score


def relative_strength_index(
    prices: Optional[pd.Series],
    periods: int = 14,
    default_score: float = 0.5
) -> float:
    """
    Calculate RSI (Relative Strength Index).
    
    Classic technical indicator (0-100 scale, mapped to 0-1).
    
    Args:
        prices: Price series
        periods: RSI period
        default_score: Default score
        
    Returns:
        RSI score in [0, 1]
    """
    try:
        if prices is None or prices.empty or len(prices) < periods + 1:
            return default_score
        
        # Calculate price changes
        delta = prices.diff()
        
        # Separate gains and losses
        gain = (delta.where(delta > 0, 0)).rolling(window=periods).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=periods).mean()
        
        # Calculate RS and RSI
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        # Get current RSI
        current_rsi = rsi.iloc[-1]
        
        if pd.isna(current_rsi):
            return default_score
        
        # Map RSI (0-100) to score (0-1)
        # Oversold < 30: score 0.8 (reversal potential)
        # Neutral 30-70: score based on position
        # Overbought > 70: score 0.3 (correction risk)
        
        if current_rsi < 30:
            score = 0.75
        elif current_rsi < 50:
            score = 0.55 + (current_rsi - 30) / 40 * 0.15
        elif current_rsi < 70:
            score = 0.65 - (current_rsi - 50) / 20 * 0.15
        else:
            score = 0.35
        
        logger.debug(f"RSI score: RSI={current_rsi:.2f}, score={score:.4f}")
        return float(np.clip(score, 0.0, 1.0))
        
    except Exception as e:
        logger.warning(f"Error computing RSI: {e}")
        return default_score


def beta_score(
    stock_returns: Optional[pd.Series],
    benchmark_returns: Optional[pd.Series],
    default_score: float = 0.5
) -> float:
    """
    Calculate beta score (market sensitivity).
    
    Beta > 1: More volatile than market
    Beta = 1: Same volatility as market
    Beta < 1: Less volatile than market
    
    Args:
        stock_returns: Stock returns series
        benchmark_returns: Benchmark returns series
        default_score: Default score
        
    Returns:
        Beta score in [0, 1]
    """
    try:
        if (stock_returns is None or benchmark_returns is None or
                stock_returns.empty or benchmark_returns.empty):
            return default_score
        
        if len(stock_returns) != len(benchmark_returns):
            return default_score
        
        # Calculate beta
        covariance = np.cov(stock_returns, benchmark_returns)[0][1]
        benchmark_variance = np.var(benchmark_returns)
        
        if benchmark_variance == 0:
            return default_score
        
        beta = covariance / benchmark_variance
        
        # Score: lower beta (less volatile) = higher score for risk-averse
        # But moderate beta (0.8-1.2) might be preferred
        if beta < 0.8:
            score = 0.60
        elif beta < 1.0:
            score = 0.70
        elif beta < 1.2:
            score = 0.65
        elif beta < 1.5:
            score = 0.50
        else:
            score = 0.35
        
        logger.debug(f"Beta score: beta={beta:.4f}, score={score:.4f}")
        return float(score)
        
    except Exception as e:
        logger.warning(f"Error computing beta score: {e}")
        return default_score

