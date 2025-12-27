# data/market_data.py

import yfinance as yf
import pandas as pd


def get_price_data(ticker: str, period: str = "10y") -> pd.DataFrame:
    """
    Fetch adjusted price data for a given ticker.
    """
    df = yf.download(
        ticker,
        period=period,
        auto_adjust=True,
        progress=False
    )

    if df.empty:
        raise ValueError(f"No price data returned for {ticker}")

    df = df[["Open", "High", "Low", "Close", "Volume"]]
    df.dropna(inplace=True)

    return df


def get_aligned_market_data(
    stock_ticker: str,
    benchmark_ticker: str,
    period: str = "10y"
):
    """
    Fetch and align stock & benchmark price data on common dates.
    """
    stock = get_price_data(stock_ticker, period)
    benchmark = get_price_data(benchmark_ticker, period)

    combined = stock.join(
        benchmark[["Close"]].rename(columns={"Close": "Benchmark_Close"}),
        how="inner"
    )

    if combined.empty:
        raise ValueError("No overlapping dates between stock and benchmark")

    return combined
