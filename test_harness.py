"""Tests that try to cheat. If any of these fail, the harness is leaking the future."""

import pandas as pd
from harness import PointInTimeData

# Fake data so tests run instantly with no internet.
dates = pd.date_range("2020-01-01", periods=10)  # Jan 1 .. Jan 10
fake = pd.DataFrame({"AAA": range(100, 110)}, index=dates)
data = PointInTimeData(fake)


def test_no_future_rows():
    got = data.get_prices("AAA", as_of="2020-01-05")
    assert got.index.max() < pd.Timestamp("2020-01-05")


def test_as_of_day_itself_is_hidden():
    got = data.get_prices("AAA", as_of="2020-01-05")
    assert pd.Timestamp("2020-01-05") not in got.index


def test_earlier_date_shows_less_data():
    early = data.get_prices("AAA", as_of="2020-01-03")
    late = data.get_prices("AAA", as_of="2020-01-08")
    assert len(early) < len(late)


if __name__ == "__main__":
    test_no_future_rows()
    test_as_of_day_itself_is_hidden()
    test_earlier_date_shows_less_data()
    print("All 3 tests passed: the harness does not leak the future.")
