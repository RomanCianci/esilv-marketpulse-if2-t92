import numpy as np
import pandas as pd
import pytest

from src.data import provider
from src.data.provider import TICKERS, align_prices


def make_prices():
    dates = pd.to_datetime(["2026-01-02", "2026-01-05", "2026-01-06"])
    return pd.DataFrame(
        {
            "PLTR": [100.0, 110.0, 121.0],
            "DDOG": [50.0, 45.0, 60.0],
            "^NDX": [200.0, 210.0, 220.0],
        },
        index=dates,
    )


def test_align_keeps_only_common_dates():
    # each ticker has its own calendar, only 01-05 and 01-06 are shared
    days = pd.to_datetime(["2026-01-02", "2026-01-05", "2026-01-06", "2026-01-07"])
    pltr = pd.Series([100.0, 110.0, 121.0], index=days[:3])
    ddog = pd.Series([45.0, 60.0, 61.0], index=days[1:])
    ndx = pd.Series([200.0, 210.0, 220.0, 230.0], index=days)
    prices = pd.DataFrame({"PLTR": pltr, "DDOG": ddog, "^NDX": ndx})

    result = align_prices(prices)

    assert list(result.index) == list(pd.to_datetime(["2026-01-05", "2026-01-06"]))
    assert not result.isna().any().any()


def test_align_sorts_dates_and_orders_columns():
    prices = make_prices().iloc[::-1]
    prices = prices[["^NDX", "DDOG", "PLTR"]]

    result = align_prices(prices)

    assert list(result.columns) == TICKERS
    assert result.index.is_monotonic_increasing


def test_align_drops_rows_with_missing_values():
    prices = make_prices()
    prices.loc["2026-01-05", "DDOG"] = np.nan

    result = align_prices(prices)

    # the incomplete day is removed, nothing is filled artificially
    assert len(result) == 2
    assert pd.Timestamp("2026-01-05") not in result.index


def test_align_rejects_missing_ticker():
    prices = make_prices().drop(columns="DDOG")

    with pytest.raises(ValueError, match="Missing ticker columns"):
        align_prices(prices)


def test_align_rejects_too_few_common_dates():
    prices = make_prices()
    prices.loc["2026-01-05":, "PLTR"] = np.nan

    with pytest.raises(ValueError, match="Not enough common observations"):
        align_prices(prices)


def test_align_rejects_index_without_dates():
    prices = make_prices().reset_index(drop=True)

    with pytest.raises(TypeError, match="Invalid date index"):
        align_prices(prices)


def test_align_rejects_duplicate_dates():
    prices = make_prices()
    prices.index = pd.to_datetime(["2026-01-02", "2026-01-02", "2026-01-06"])

    with pytest.raises(ValueError, match="Invalid or duplicate dates"):
        align_prices(prices)


@pytest.mark.parametrize("bad_price", [0.0, -5.0, np.inf])
def test_align_rejects_invalid_prices(bad_price):
    prices = make_prices()
    prices.loc["2026-01-06", "PLTR"] = bad_price

    with pytest.raises(ValueError, match="Invalid closing prices"):
        align_prices(prices)


class EmptyTicker:
    # fake yfinance ticker: yahoo returns nothing
    def __init__(self, ticker):
        self.ticker = ticker

    def history(self, **kwargs):
        return pd.DataFrame()


class FakeTicker:
    # fake yfinance ticker with three days of closes, in new york time like yahoo
    def __init__(self, ticker):
        self.ticker = ticker

    def history(self, **kwargs):
        dates = pd.date_range("2026-01-05", periods=3, freq="D", tz="America/New_York")
        return pd.DataFrame({"Close": [10.0, 11.0, 12.0]}, index=dates)


def test_get_prices_fails_when_data_is_unavailable(monkeypatch):
    monkeypatch.setattr(provider.yf, "Ticker", EmptyTicker)

    with pytest.raises(ValueError, match="No data returned"):
        provider.get_prices()


def test_get_prices_works_without_internet(monkeypatch):
    monkeypatch.setattr(provider.yf, "Ticker", FakeTicker)

    result = provider.get_prices()

    assert list(result.columns) == TICKERS
    assert len(result) == 3
    assert result.index.tz is None
