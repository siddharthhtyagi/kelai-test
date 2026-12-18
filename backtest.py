"""The judge: takes an idea, replays history week by week, and reports how it did."""

import numpy as np
import pandas as pd


def evaluate(idea, data, tickers, start, end, step=5, cost=0.001):
    """Score an idea over the period start..end.

    idea:  a function. Gets a stock's PAST prices, returns a number (higher = more bullish).
    step:  rebalance every `step` trading days (5 = about weekly).
    cost:  fake trading cost per period, as a fraction (0.001 = 0.1%).

    Each period we buy the top third of stocks by score, and "short" the bottom third
    (bet against them). The result for the period is: (avg return of top) - (avg return
    of bottom) - cost. A good idea makes this positive on average.
    """
    days = data.trading_days
    days = days[(days >= pd.Timestamp(start)) & (days <= pd.Timestamp(end))]
    rebalance_days = days[::step]

    period_results = []
    for today, next_day in zip(rebalance_days[:-1], rebalance_days[1:]):
        scores = {}
        for t in tickers:
            past = data.get_prices(t, as_of=today)  # the ONLY way the idea sees data
            if len(past) < 60:  # not enough history yet
                continue
            scores[t] = idea(past)

        if len(scores) < 6:
            continue

        ranked = sorted(scores, key=scores.get)
        k = len(ranked) // 3
        bottom, top = ranked[:k], ranked[-k:]

        def avg_return(group):
            rets = [data.price_on(t, next_day) / data.price_on(t, today) - 1 for t in group]
            return np.mean(rets)

        period_results.append(avg_return(top) - avg_return(bottom) - cost)

    results = pd.Series(period_results)
    # "luck check": how many times bigger is the average than the typical random wobble?
    # Rule of thumb: below 2 could easily be luck. Above 2 is worth taking seriously.
    wobble = results.std() / np.sqrt(len(results))
    return {
        "periods": len(results),
        "avg_per_period": results.mean(),
        "pct_periods_positive": (results > 0).mean(),
        "luck_check": results.mean() / wobble if wobble > 0 else 0.0,
    }
