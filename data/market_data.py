"""
Market data ingestion module
Fetches and processes stock and benchmark price data from yfinance
"""

import logging
from typing import Dict, Tuple, Optional
import yfinance as yf
import pandas as pd
import numpy as np
from core.exceptions import DataFetchError, DataValidationError

logger = logging.getLogger(__name__)


def validate_dataframe(df: pd.DataFrame, ticker: str, min_rows: int = 20) -> pd.DataFrame:
    """
    Validate market data dataframe
    
    Args:
        df: DataFrame to validate
        ticker: Ticker symbol for error reporting
        min_rows: Minimum required rows
        
    Returns:
        Validated DataFrame
        
    Raises:
        DataValidationError: If validation fails
    """
    if df.empty:
        raise DataValidationError(
            f"Empty dataframe for ticker {ticker}",
            ticker=ticker,
            details={"reason": "No data returned from source"}
        )
    
    if len(df) < min_rows:
        raise DataValidationError(
            f"Insufficient data for ticker {ticker} (got {len(df)} rows, need {min_rows})",
            ticker=ticker,
            details={"rows": len(df), "min_required": min_rows}
        )
    
    required_columns = {"Open", "High", "Low", "Close", "Volume"}
    missing_columns = required_columns - set(df.columns)
    if missing_columns:
        raise DataValidationError(
            f"Missing required columns for {ticker}: {missing_columns}",
            ticker=ticker,
            details={"missing": list(missing_columns)}
        )
    
    # Check for excessive NaN values
    nan_ratio = df.isnull().sum().sum() / (len(df) * len(df.columns))
    if nan_ratio > 0.1:  # More than 10% NaN
        raise DataValidationError(
            f"Excessive NaN values in data for {ticker} ({nan_ratio:.2%})",
            ticker=ticker,
            details={"nan_ratio": nan_ratio}
        )
    
    return df


def get_price_data(
    ticker: str,
    period: str = "10y",
    auto_adjust: bool = True
) -> pd.DataFrame:
    """
    Fetch adjusted price data for a given ticker.
    
    Args:
        ticker: Stock ticker symbol
        period: Historical period (e.g., "10y", "5y", "1y")
        auto_adjust: Whether to auto-adjust for splits and dividends
        
    Returns:
        DataFrame with OHLCV data
        
    Raises:
        DataFetchError: If unable to fetch data
        DataValidationError: If data validation fails
    """
    try:
        logger.info(f"Fetching price data for {ticker} (period: {period})")
        
        df = yf.download(
            ticker,
            period=period,
            auto_adjust=auto_adjust,
            progress=False,
            prepost=False,  # Exclude pre/post market
            repair=True  # Repair data if needed
        )
        
        if df.empty:
            raise DataFetchError(
                f"No price data returned for {ticker}",
                ticker=ticker,
                details={"period": period}
            )
        
        # Ensure single-level columns
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        
        # Select relevant columns
        df = df[["Open", "High", "Low", "Close", "Volume"]].copy()
        
        # Drop NaN rows and validate
        df.dropna(inplace=True)
        df = validate_dataframe(df, ticker)
        
        logger.info(f"Successfully fetched {len(df)} rows for {ticker}")
        return df
        
    except DataFetchError:
        raise
    except DataValidationError:
        raise
    except Exception as e:
        logger.error(f"Error fetching price data for {ticker}: {str(e)}")
        raise DataFetchError(
            f"Failed to fetch price data for {ticker}: {str(e)}",
            ticker=ticker,
            details={"error_type": type(e).__name__}
        )


def get_aligned_market_data(
    stock_ticker: str,
    benchmark_ticker: str,
    period: str = "10y"
) -> pd.DataFrame:
    """
    Fetch and align stock & benchmark price data on common dates.
    
    Args:
        stock_ticker: Stock ticker symbol
        benchmark_ticker: Benchmark ticker symbol
        period: Historical period
        
    Returns:
        Aligned DataFrame with stock and benchmark close prices
        
    Raises:
        DataFetchError: If unable to fetch data
        DataValidationError: If alignment fails
    """
    try:
        logger.info(f"Fetching aligned market data for {stock_ticker} vs {benchmark_ticker}")
        
        # Fetch both datasets
        stock = get_price_data(stock_ticker, period)
        benchmark = get_price_data(benchmark_ticker, period)
        
        # Join on common dates (inner join)
        combined = stock.join(
            benchmark[["Close"]].rename(columns={"Close": "Benchmark_Close"}),
            how="inner"
        )
        
        if combined.empty:
            raise DataValidationError(
                f"No overlapping dates between {stock_ticker} and {benchmark_ticker}",
                details={
                    "stock_rows": len(stock),
                    "benchmark_rows": len(benchmark)
                }
            )
        
        logger.info(
            f"Successfully aligned {len(combined)} common trading days "
            f"for {stock_ticker} and {benchmark_ticker}"
        )
        
        return combined
        
    except (DataFetchError, DataValidationError):
        raise
    except Exception as e:
        logger.error(f"Error aligning market data: {str(e)}")
        raise DataFetchError(
            f"Failed to align market data: {str(e)}",
            details={"stock": stock_ticker, "benchmark": benchmark_ticker}
        )


def calculate_returns(
    prices: pd.Series,
    periods: Optional[list] = None
) -> pd.DataFrame:
    """
    Calculate returns at multiple periods.
    
    Args:
        prices: Price series
        periods: List of periods (in days) to calculate returns for
        
    Returns:
        DataFrame with returns at specified periods
    """
    if periods is None:
        periods = [1, 5, 20, 63, 126, 252]  # 1d, 1w, 1m, 3m, 6m, 1y
    
    returns = pd.DataFrame(index=prices.index)
    
    for period in periods:
        if period <= len(prices):
            returns[f"return_{period}d"] = prices.pct_change(periods=period)
    
    return returns


def get_rolling_statistics(
    prices: pd.Series,
    window: int = 20
) -> pd.DataFrame:
    """
    Calculate rolling volatility and other statistics.
    
    Args:
        prices: Price series
        window: Rolling window size
        
    Returns:
        DataFrame with rolling statistics
    """
    returns = prices.pct_change()
    
    stats = pd.DataFrame(index=prices.index)
    stats["volatility"] = returns.rolling(window=window).std()
    stats["rolling_mean"] = prices.rolling(window=window).mean()
    stats["rolling_std"] = prices.rolling(window=window).std()
    
    return stats

