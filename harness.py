"""The testing box: it only ever shows data from BEFORE the date you ask about."""

import pandas as pd


class PointInTimeData:
    def __init__(self, prices: pd.DataFrame):
        # prices: a table. Rows = dates, columns = stock tickers, values = closing price.
        self._prices = prices.sort_index()

    @classmethod
    def download(cls, tickers, start="2015-01-01", end="2025-12-31"):
        import yfinance as yf

        raw = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False)
        return cls(raw["Close"])

    def get_prices(self, ticker, as_of):
        """Closing prices for `ticker` strictly BEFORE the `as_of` date.

        Strictly before, because a day's closing price isn't known until that
        day is over. On the morning of `as_of`, you only know yesterday and earlier.
        """
        as_of = pd.Timestamp(as_of)
        series = self._prices[ticker].dropna()
        return series[series.index < as_of]

    # ---- JUDGE-ONLY helpers: the AI's ideas never get access to these ----

    @property
    def trading_days(self):
        return self._prices.index

    def price_on(self, ticker, date):
        """The closing price ON a date. Only the judge uses this, to see what happened next."""
        return self._prices.loc[pd.Timestamp(date), ticker]
