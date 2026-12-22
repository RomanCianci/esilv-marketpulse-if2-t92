import pandas as pd


def daily_returns(prices):
    return prices.pct_change(fill_method=None).dropna()


def base_100(prices):
    return 100 * prices / prices.iloc[0]


def cumulative_performance(prices):
    return prices / prices.iloc[0] - 1


def relative_performance(prices, benchmark="^NDX"):
    perf = cumulative_performance(prices)
    return perf.drop(columns=benchmark).sub(perf[benchmark], axis=0)
