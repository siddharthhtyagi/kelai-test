"""20 trading ideas. Each takes a stock's PAST closing prices (a pandas Series, oldest
first, last value = yesterday) and returns a score. Higher score = more bullish."""

import numpy as np


def _ret(past, days):
    """Return over the last `days` trading days, or 0 if there isn't enough history."""
    if len(past) <= days:
        return 0.0
    return past.iloc[-1] / past.iloc[-1 - days] - 1


def _daily(past, days):
    return past.pct_change().dropna().iloc[-days:]


# --- momentum: winners keep winning ---
def mom_5(past): return _ret(past, 5)
def mom_20(past): return _ret(past, 20)
def mom_60(past): return _ret(past, 60)
def mom_120(past): return _ret(past, 120)


def mom_skip_month(past):
    """6-month return, ignoring the most recent month."""
    if len(past) <= 120:
        return 0.0
    return past.iloc[-21] / past.iloc[-121] - 1


# --- reversal: losers bounce back ---
def rev_1(past): return -_ret(past, 1)
def rev_5(past): return -_ret(past, 5)
def rev_20(past): return -_ret(past, 20)


# --- trend / moving averages ---
def above_50d_avg(past):
    return past.iloc[-1] / past.iloc[-50:].mean() - 1


def below_50d_avg(past):
    return -(past.iloc[-1] / past.iloc[-50:].mean() - 1)


def near_60d_high(past):
    return past.iloc[-1] / past.iloc[-60:].max()


def far_from_60d_high(past):
    return -(past.iloc[-1] / past.iloc[-60:].max())


def trend_slope(past):
    y = np.log(past.iloc[-60:].values)
    return np.polyfit(np.arange(len(y)), y, 1)[0]


# --- risk: calm vs wild stocks ---
def low_volatility(past): return -_daily(past, 60).std()
def high_volatility(past): return _daily(past, 60).std()


def smooth_riser(past):
    """Return per unit of wobble over 60 days."""
    d = _daily(past, 60)
    return d.mean() / d.std() if d.std() > 0 else 0.0


def avoid_big_drops(past):
    """Penalize stocks with a bad worst day recently."""
    return _daily(past, 60).min()


# --- other shapes ---
def mostly_up_days(past):
    return (_daily(past, 20) > 0).mean()


def mostly_down_days(past):
    return -(_daily(past, 20) > 0).mean()


def accelerating(past):
    """Is the last 10 days stronger than the 10 days before that?"""
    return _ret(past, 10) - (past.iloc[-11] / past.iloc[-21] - 1)


ALL_IDEAS = [
    mom_5, mom_20, mom_60, mom_120, mom_skip_month,
    rev_1, rev_5, rev_20,
    above_50d_avg, below_50d_avg, near_60d_high, far_from_60d_high, trend_slope,
    low_volatility, high_volatility, smooth_riser, avoid_big_drops,
    mostly_up_days, mostly_down_days, accelerating,
]
