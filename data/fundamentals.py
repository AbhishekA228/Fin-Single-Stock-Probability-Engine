"""
Fundamental data ingestion module
Fetches financial data from yfinance (income statement, balance sheet, cashflow, etc.)
"""

import logging
from typing import Dict, Any, Optional
import yfinance as yf
import pandas as pd
from core.exceptions import DataFetchError

logger = logging.getLogger(__name__)


def get_fundamentals(ticker: str) -> Dict[str, Any]:
    """
    Fetch comprehensive fundamental data for a stock.
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        Dictionary with financial statements and info
        
    Raises:
        DataFetchError: If unable to fetch data
    """
    try:
        logger.info(f"Fetching fundamental data for {ticker}")
        
        stock = yf.Ticker(ticker)
        
        # Fetch financial data with error handling
        financials = None
        balance_sheet = None
        cashflow = None
        info = {}
        
        try:
            financials = stock.financials
            logger.debug(f"Fetched income statement for {ticker}")
        except Exception as e:
            logger.warning(f"Could not fetch income statement for {ticker}: {e}")
        
        try:
            balance_sheet = stock.balance_sheet
            logger.debug(f"Fetched balance sheet for {ticker}")
        except Exception as e:
            logger.warning(f"Could not fetch balance sheet for {ticker}: {e}")
        
        try:
            cashflow = stock.cashflow
            logger.debug(f"Fetched cashflow statement for {ticker}")
        except Exception as e:
            logger.warning(f"Could not fetch cashflow for {ticker}: {e}")
        
        try:
            info = stock.info
            logger.debug(f"Fetched company info for {ticker}")
        except Exception as e:
            logger.warning(f"Could not fetch company info for {ticker}: {e}")
        
        if not info:
            raise DataFetchError(
                f"Unable to fetch fundamental data for {ticker}",
                ticker=ticker,
                details={"reason": "No data available"}
            )
        
        result = {
            "financials": financials,
            "balance_sheet": balance_sheet,
            "cashflow": cashflow,
            "info": info
        }
        
        logger.info(f"Successfully fetched fundamental data for {ticker}")
        return result
        
    except DataFetchError:
        raise
    except Exception as e:
        logger.error(f"Error fetching fundamentals for {ticker}: {str(e)}")
        raise DataFetchError(
            f"Failed to fetch fundamental data for {ticker}: {str(e)}",
            ticker=ticker,
            details={"error_type": type(e).__name__}
        )


def get_company_info(ticker: str) -> Dict[str, Any]:
    """
    Fetch company metadata and basic info.
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        Dictionary with company information
        
    Raises:
        DataFetchError: If unable to fetch data
    """
    try:
        logger.info(f"Fetching company info for {ticker}")
        stock = yf.Ticker(ticker)
        info = stock.info
        
        if not info:
            raise DataFetchError(
                f"Unable to fetch company info for {ticker}",
                ticker=ticker
            )
        
        logger.info(f"Successfully fetched company info for {ticker}")
        return info
        
    except Exception as e:
        logger.error(f"Error fetching company info for {ticker}: {str(e)}")
        raise DataFetchError(
            f"Failed to fetch company info for {ticker}: {str(e)}",
            ticker=ticker
        )


def get_income_statement(ticker: str) -> Optional[pd.DataFrame]:
    """
    Fetch income statement data.
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        Income statement DataFrame or None if unavailable
    """
    try:
        stock = yf.Ticker(ticker)
        return stock.financials
    except Exception as e:
        logger.warning(f"Could not fetch income statement for {ticker}: {e}")
        return None


def get_balance_sheet(ticker: str) -> Optional[pd.DataFrame]:
    """
    Fetch balance sheet data.
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        Balance sheet DataFrame or None if unavailable
    """
    try:
        stock = yf.Ticker(ticker)
        return stock.balance_sheet
    except Exception as e:
        logger.warning(f"Could not fetch balance sheet for {ticker}: {e}")
        return None


def get_cashflow(ticker: str) -> Optional[pd.DataFrame]:
    """
    Fetch cashflow statement data.
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        Cashflow DataFrame or None if unavailable
    """
    try:
        stock = yf.Ticker(ticker)
        return stock.cashflow
    except Exception as e:
        logger.warning(f"Could not fetch cashflow for {ticker}: {e}")
        return None


def safe_get(d: Dict[str, Any], key: str, default: Any = None) -> Any:
    """
    Safely get a value from a dictionary.
    
    Args:
        d: Dictionary to access
        key: Key to retrieve
        default: Default value if key not found
        
    Returns:
        Value or default
    """
    return d.get(key, default)

