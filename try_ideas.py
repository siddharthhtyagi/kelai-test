"""Try two hand-written ideas through the judge: one real-ish, one pure noise."""

import random

from backtest import evaluate
from harness import PointInTimeData

# List A: picked TODAY. Full of companies we now know did great. Biased (hindsight).
TICKERS = [
    "AAPL", "MSFT", "AMZN", "GOOGL", "META", "NVDA", "JPM", "BAC", "XOM", "CVX",
    "JNJ", "PFE", "WMT", "KO", "PEP", "DIS", "INTC", "CSCO", "HD", "MCD",
]

# List B: big US companies as of the start of 2015, including ones that later struggled
# (GE, IBM, AT&T, Exxon). Fairer, but still only includes companies that survived to today.
TICKERS_2015 = [
    "AAPL", "XOM", "MSFT", "JNJ", "WMT", "GE", "WFC", "PG", "JPM", "CVX",
    "KO", "PFE", "IBM", "ORCL", "VZ", "T", "CSCO", "INTC", "MRK", "DIS",
]

TRAIN = ("2015-01-01", "2020-12-31")  # the idea may be tuned on these years
TEST = ("2021-01-01", "2025-12-31")   # unseen years: the real exam


def momentum(past):
    """Idea 1: stocks that rose over the last 20 days keep rising."""
    return past.iloc[-1] / past.iloc[-21] - 1


def coin_flip(past):
    """Idea 2: pure noise. A good judge should NOT be impressed by this."""
    return random.random()


if __name__ == "__main__":
    data = PointInTimeData.download(TICKERS)
    for name, idea in [("momentum", momentum), ("coin_flip", coin_flip)]:
        for label, (start, end) in [("train", TRAIN), ("test ", TEST)]:
            r = evaluate(idea, data, TICKERS, start, end)
            print(
                f"{name:10s} {label}  avg/week: {r['avg_per_period']:+.3%}   "
                f"weeks positive: {r['pct_periods_positive']:.0%}   ({r['periods']} weeks)"
            )
