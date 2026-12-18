"""Run every idea through the judge on train years and unseen test years, then report."""

from backtest import evaluate
from harness import PointInTimeData
from ideas import ALL_IDEAS
from try_ideas import TEST, TICKERS, TICKERS_2015, TRAIN


def run(tickers, label):
    data = PointInTimeData.download(tickers)

    rows = []
    for idea in ALL_IDEAS:
        tr = evaluate(idea, data, tickers, *TRAIN)
        te = evaluate(idea, data, tickers, *TEST)
        rows.append((idea.__name__, tr, te))

    print(f"\n===== {label} =====")
    print(f"{'idea':18s} {'train avg/wk':>13s} {'train luck':>10s} {'test avg/wk':>13s} {'test luck':>10s}")
    for name, tr, te in sorted(rows, key=lambda r: -r[1]["avg_per_period"]):
        print(
            f"{name:18s} {tr['avg_per_period']:>+13.3%} {tr['luck_check']:>10.2f} "
            f"{te['avg_per_period']:>+13.3%} {te['luck_check']:>10.2f}"
        )

    looked_good = [r for r in rows if r[1]["avg_per_period"] > 0]
    survived = [r for r in looked_good if r[2]["avg_per_period"] > 0]
    convincing = [r for r in survived if r[2]["luck_check"] > 2]

    print()
    print(f"Ideas tried:                         {len(rows)}")
    print(f"Looked good on train years (avg>0):  {len(looked_good)}")
    print(f"...and still positive on test years: {len(survived)}")
    print(f"...and beat luck on test (check>2):  {len(convincing)}")
    return [r[0] for r in survived]


if __name__ == "__main__":
    a = run(TICKERS, "List A: picked today (biased)")
    b = run(TICKERS_2015, "List B: big companies as of 2015 (fairer)")
    print("\nSurvivors on list A:", a)
    print("Survivors on list B:", b)
