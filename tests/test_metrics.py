import pandas as pd
import pytest

from src.analytics.metrics import (
    base_100,
    cumulative_performance,
    daily_returns,
    relative_performance,
)


def make_prices():
    # three trading days with round numbers, easy to check by hand
    dates = pd.to_datetime(["2026-01-02", "2026-01-05", "2026-01-06"])
    return pd.DataFrame(
        {
            "PLTR": [100.0, 110.0, 121.0],
            "DDOG": [50.0, 45.0, 60.0],
            "^NDX": [200.0, 210.0, 220.0],
        },
        index=dates,
    )


def test_base_100_starts_at_100():
    result = base_100(make_prices())

    assert result.iloc[0].tolist() == pytest.approx([100.0, 100.0, 100.0])
    assert result.iloc[-1].tolist() == pytest.approx([121.0, 120.0, 110.0])


def test_daily_returns_are_decimals():
    result = daily_returns(make_prices())

    # the first day has no previous close, so it is dropped
    assert len(result) == 2
    assert result["PLTR"].tolist() == pytest.approx([0.10, 0.10])
    assert result["DDOG"].tolist() == pytest.approx([-0.10, 60 / 45 - 1])
    assert result["^NDX"].tolist() == pytest.approx([0.05, 220 / 210 - 1])


def test_cumulative_performance_is_decimal():
    result = cumulative_performance(make_prices())

    assert result.iloc[0].tolist() == pytest.approx([0.0, 0.0, 0.0])
    assert result.iloc[-1].tolist() == pytest.approx([0.21, 0.20, 0.10])


def test_relative_performance_against_ndx():
    result = relative_performance(make_prices())

    # the benchmark column disappears, only the two stocks are compared
    assert list(result.columns) == ["PLTR", "DDOG"]
    assert result.iloc[0].tolist() == pytest.approx([0.0, 0.0])
    # day 2: pltr +10 % vs ndx +5 %, ddog -10 % vs ndx +5 %
    assert result.iloc[1].tolist() == pytest.approx([0.05, -0.15])
    # last day: pltr +21 % vs ndx +10 %, ddog +20 % vs ndx +10 %
    assert result.iloc[-1].tolist() == pytest.approx([0.11, 0.10])


def test_metrics_do_not_modify_prices():
    prices = make_prices()
    copy = prices.copy()

    base_100(prices)
    daily_returns(prices)
    relative_performance(prices)

    pd.testing.assert_frame_equal(prices, copy)
