"""Tests for the JUDGE, using made-up prices that are pure random noise.

On pure noise there is nothing to find, so an honest idea must score about zero.
Then we plant a leak on purpose (let the idea see 10 days of the future) and check
the judge lights up. If it doesn't, the judge couldn't be trusted to notice a leak.
"""

import numpy as np
import pandas as pd

from backtest import evaluate
from harness import PointInTimeData
from ideas import mom_5


def make_noise_prices(n_stocks=20, seed=0):
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2015-01-01", "2025-12-31")
    returns = rng.normal(0.0, 0.015, size=(len(dates), n_stocks))
    prices = 100 * np.exp(np.cumsum(returns, axis=0))
    return pd.DataFrame(prices, index=dates, columns=[f"S{i}" for i in range(n_stocks)])


class LeakyData(PointInTimeData):
    """A deliberately BROKEN harness: it shows 10 calendar days of the future."""

    def get_prices(self, ticker, as_of):
        cutoff = pd.Timestamp(as_of) + pd.Timedelta(days=10)
        series = self._prices[ticker].dropna()
        return series[series.index < cutoff]


PRICES = make_noise_prices()
TICKERS = list(PRICES.columns)
PERIOD = ("2016-01-01", "2025-12-31")


def test_honest_harness_finds_nothing_in_noise():
    r = evaluate(mom_5, PointInTimeData(PRICES), TICKERS, *PERIOD)
    assert r["luck_check"] < 2, f"judge invented a pattern in pure noise: {r}"


def test_planted_leak_is_detected():
    r = evaluate(mom_5, LeakyData(PRICES), TICKERS, *PERIOD)
    assert r["luck_check"] > 5, f"judge failed to notice a planted leak: {r}"


if __name__ == "__main__":
    honest = evaluate(mom_5, PointInTimeData(PRICES), TICKERS, *PERIOD)
    leaky = evaluate(mom_5, LeakyData(PRICES), TICKERS, *PERIOD)
    print(f"honest harness on noise: luck check = {honest['luck_check']:+.2f}  (should be below 2)")
    print(f"leaky harness on noise:  luck check = {leaky['luck_check']:+.2f}  (should be above 5)")
    test_honest_harness_finds_nothing_in_noise()
    test_planted_leak_is_detected()
    print("Both judge tests passed: it finds nothing in noise, and it catches a planted leak.")
