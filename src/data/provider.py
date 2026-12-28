import numpy as np
import pandas as pd
import yfinance as yf

TICKERS = ["PLTR", "DDOG", "^NDX"]


def get_prices() -> pd.DataFrame:
    series = {}

    for ticker in TICKERS:
        history = yf.Ticker(ticker).history(
            period="1y",
            interval="1d",
            auto_adjust=False,
            timeout=30,
        )

        if history.empty:
            raise ValueError(f"No data returned for {ticker}")

        close = history["Close"].copy()
        close.index = close.index.tz_localize(None)
        series[ticker] = close

    prices = pd.DataFrame(series)

    return align_prices(prices)


def align_prices(prices: pd.DataFrame) -> pd.DataFrame:
    if not all(ticker in prices.columns for ticker in TICKERS):
        raise ValueError("Missing ticker columns")

    if not isinstance(prices.index, pd.DatetimeIndex):
        raise TypeError("Invalid date index")

    if not prices.index.is_unique or prices.index.hasnans:
        raise ValueError("Invalid or duplicate dates")

    initial_count = len(prices)
    prices = prices[TICKERS].sort_index().dropna()
    prices.attrs["dropped_dates"] = initial_count - len(prices)

    if len(prices) < 2:
        raise ValueError("Not enough common observations")

    if not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any().any():
        raise ValueError("Invalid closing prices")

    return prices
